"""Data-derived conditional responses for five weather variables; two structural assumptions flagged."""
import numpy as np
import pandas as pd
from .feature_engineering import transform
from .factor_registry import UNITS
from .config import RAW_TO_DRIVER, ECONOMIC

def analyze(model,df,climatology,run_id,version):
    effects=[]; curves=[]
    base=model.predict(transform(df,climatology))*df.month.dt.days_in_month.to_numpy()
    month=df.month.dt.month
    for raw,group in RAW_TO_DRIVER.items():
        values=df[raw].astype(float)
        profile=climatology[raw]
        dep=values-month.map(profile).astype(float)
        lo,hi=float(dep.quantile(.1)),float(dep.quantile(.9))
        def changed(offset):
            d=df.copy();d[raw]=month.map(profile).astype(float)+offset
            if raw in ('cdd_18','hdd_18','heatwave_days','precipitation_mm'):d[raw]=d[raw].clip(lower=0.)
            if raw=='heatwave_days':d[raw]=d[raw].clip(upper=d.month.dt.days_in_month)
            pred=model.predict(transform(d,climatology))*d.month.dt.days_in_month.to_numpy()
            return pred
        for offset in np.linspace(lo,hi,15):
            p=changed(offset)
            curves.append(dict(factor=raw,factor_group=group,factor_value=float(offset),value_type='departure_from_month_specific_mean',reference_value=0.,average_delta_gwh=float(np.mean(p-base)),average_scenario_pred_gwh=float(np.mean(p)),unit=UNITS[raw],interpretation='MODEL_RESPONSE_NOT_CAUSAL',run_id=run_id,dataset_version=version,status='SUCCEEDED'))
        delta=float(np.mean(changed(hi)-changed(lo)))
        effects.append(dict(factor=raw,factor_group=group,comparison_low_anomaly=lo,comparison_high_anomaly=hi,mean_delta_gwh=delta,unit=UNITS[raw],direction='positive' if delta>0.01 else 'negative' if delta < -.01 else 'near_zero',interpretation='MONTH_CONDITIONAL_ASSOCIATION_NOT_CAUSAL',run_id=run_id,dataset_version=version,status='SUCCEEDED'))
    for raw in ECONOMIC:
        effects.append(dict(factor=raw,factor_group='structural_assumptions',comparison_low_anomaly=np.nan,comparison_high_anomaly=np.nan,mean_delta_gwh=np.nan,unit=UNITS[raw],direction='not_estimated',interpretation='USER_SUPPLIED_ELASTICITY_REQUIRED_NO_DATA_DERIVED_WEIGHT',run_id=run_id,dataset_version=version,status='PARTIAL'))
    return pd.DataFrame(effects),pd.DataFrame(curves)
