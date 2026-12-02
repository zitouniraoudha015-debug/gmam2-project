"""Five weather-only scenario factors with model-derived demand response."""
import itertools
import numpy as np
import pandas as pd
from .baseline_builder import baseline
from .feature_engineering import transform
from .config import RAW_TO_DRIVER


def simulate(bundle,df,year,month,changes,allow_extrapolation=False):
    if not isinstance(changes,dict):raise ValueError('changes must be a JSON object')
    base,source=baseline(df,bundle['climatology'],year,month)
    altered=base.copy(); warnings=[]; applied={}
    if source.startswith('FUTURE'):
        warnings.append('Future weather uses historical month means, not a meteorological forecast')
    if year>int(df.month.max().year)+1:
        warnings.append('Year beyond historical period: model time trend extrapolated; low confidence')
    supported = list(RAW_TO_DRIVER)
    unsupported = set(changes) - set(supported)
    if unsupported:
        raise ValueError(f'Unsupported What-If variables: {sorted(unsupported)}. Allowed factors: {supported}')
    for factor,v in changes.items():
        if factor not in RAW_TO_DRIVER:raise ValueError(f'Unknown variable: {factor}. Choose from {list(RAW_TO_DRIVER)}')
        v=float(v)
        if not np.isfinite(v):raise ValueError(f'{factor} must be finite')
        if factor=='heatwave_days' and (v<0 or v>int(base.month.iloc[0].days_in_month) or not v.is_integer()):
            raise ValueError('heatwave_days must be a nonnegative integer within the days of this month')
        if factor in ('cdd_18','hdd_18','precipitation_mm') and v<0:
            raise ValueError(f'{factor} cannot be negative')
        lo,hi=bundle['ranges'][factor]
        if not allow_extrapolation and not lo<=v<=hi:
            raise ValueError(f'{factor}={v} outside global historical range [{lo:.3f},{hi:.3f}]')
        if v<lo or v>hi:warnings.append(f'{factor}: outside global historical support')
        same=df.loc[df.month.dt.month==month,factor].astype(float)
        if len(same) and not same.min()<=v<=same.max():
            warnings.append(f'{factor}: outside historical observations for month {month}; extrapolation warning')
        altered.loc[0,factor]=v
        applied[factor]={'baseline':float(base[factor].iloc[0]),'scenario':v,'mode':'LEARNED_MODEL_RESPONSE'}
    weather_changes=[f for f in changes if f in RAW_TO_DRIVER]
    if len(set(weather_changes)&{'temp_mean','cdd_18','hdd_18','heatwave_days'})>=2:
        warnings.append('Weather variables are correlated; verify temperature/CDD/HDD/heatwave combinations for physical consistency')
    if any(f in weather_changes for f in ('temp_mean','cdd_18','hdd_18','heatwave_days')):
        warnings.append('Weather response is observational and conditional on held-constant weather features, not a causal estimate')
    model=bundle['model'];clim=bundle['climatology']
    def predict(frame):return float(model.predict(transform(frame,clim))[0]*frame.month.iloc[0].days_in_month)
    b=predict(base);weather_s=predict(altered)
    # Exact multi-factor Shapley attribution for <=5 edited weather variables.
    contributions=[]
    players=list(weather_changes)
    if players:
        for player in players:
            others=[f for f in players if f!=player]
            impact=0.
            for n in range(len(others)+1):
                for subset in itertools.combinations(others,n):
                    weight=(1/len(players))/max(1,__import__('math').comb(len(players)-1,n))
                    partial=base.copy()
                    for f in subset:partial.loc[0,f]=altered.loc[0,f]
                    p0=predict(partial)
                    partial.loc[0,player]=altered.loc[0,player]
                    impact+=weight*(predict(partial)-p0)
            contributions.append(dict(factor=player,factor_group=RAW_TO_DRIVER[player],delta_gwh=impact,method='exact_scenario_shapley'))
    s=weather_s
    delta=s-b
    discrepancy=delta-sum(x['delta_gwh'] for x in contributions)
    if abs(discrepancy)>1e-6:warnings.append(f'Attribution discrepancy {discrepancy:.4f} GWh')
    result=dict(year=year,month=month,baseline_gwh=b,scenario_gwh=s,delta_gwh=delta,delta_pct=100*delta/b if b else np.nan,
        baseline_source=source,applied_changes=applied,model_interpretation='CONDITIONAL_ASSOCIATIONAL_NOT_CAUSAL',warnings=warnings)
    return result,pd.DataFrame(contributions,columns=['factor','factor_group','delta_gwh','method'])
