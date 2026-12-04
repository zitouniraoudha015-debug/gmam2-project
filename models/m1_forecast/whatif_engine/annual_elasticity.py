"""January-only annual structural elasticity diagnostics for TEIP M1.

Uses one January record per year, excludes provisional January observations and
carried-forward economy. Fits differences in log demand against differences in
log GDP-per-capita and population, with strong ridge regularization. The
estimates are *exploratory* and are not independent causal elasticities.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge

ECONOMIC = ('population', 'gdp_pc_constant_usd')
OPTIONAL = ('industry_share_gdp',)


def fit_january_elasticities(df: pd.DataFrame, *, alpha: float = 3.0) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    required = {'month','demand_gwh',*ECONOMIC}
    missing = required - set(df.columns)
    if missing: raise ValueError('January elasticities missing: '+', '.join(sorted(missing)))
    january = df.loc[pd.to_datetime(df['month']).dt.month.eq(1)].copy().sort_values('month')
    january['year'] = pd.to_datetime(january['month']).dt.year
    january['demand_gwh'] = pd.to_numeric(january['demand_gwh'], errors='coerce')
    for key in (*ECONOMIC,*OPTIONAL):
        if key in january.columns:january[key] = pd.to_numeric(january[key], errors='coerce')
    if 'demand_provisional' in january.columns:
        january = january.loc[pd.to_numeric(january['demand_provisional'],errors='coerce').fillna(0).eq(0)]
    if 'econ_carried_forward' in january.columns:
        january = january.loc[pd.to_numeric(january['econ_carried_forward'],errors='coerce').fillna(0).eq(0)]
    january = january.dropna(subset=['demand_gwh',*ECONOMIC])
    january = january.loc[(january[['demand_gwh',*ECONOMIC]] > 0).all(axis=1)]
    if january['year'].duplicated().any():raise ValueError('Multiple January records in a single year')
    if len(january)<4:raise ValueError('Need at least four nonprovisional January observations')
    # Only consecutive-year changes: no silently paired multi-year jumps.
    records=[]
    for i in range(1,len(january)):
        prev, curr=january.iloc[i-1],january.iloc[i]
        if int(curr.year)-int(prev.year)!=1:continue
        rec={'year':int(curr.year),'from_year':int(prev.year),'log_demand_growth':float(np.log(curr.demand_gwh/prev.demand_gwh))}
        for key in (*ECONOMIC,*OPTIONAL):
            if key in january and pd.notna(curr.get(key)) and pd.notna(prev.get(key)) and curr[key]>0 and prev[key]>0:
                rec['log_growth_'+key]=float(np.log(curr[key]/prev[key]))
        records.append(rec)
    changes=pd.DataFrame(records)
    xcols=['log_growth_'+v for v in ECONOMIC]
    if len(changes)<3 or changes[xcols].isna().any().any():
        raise ValueError('Too few consecutive January changes for elasticity estimation')
    X=changes[xcols].to_numpy(float); y=changes.log_demand_growth.to_numpy(float)
    # Ridge with *no standardization* of tiny annual log-growth population
    # would suppress population trivially. Standardize within folds instead.
    def estimate(a,b):
        mu=a.mean(axis=0); scale=a.std(axis=0); scale=np.where(scale<1e-8,1,scale)
        xm=(a-mu)/scale; ym=b-b.mean()
        ridge=Ridge(alpha=alpha,fit_intercept=False).fit(xm,ym)
        coef=ridge.coef_/scale
        return coef, float(b.mean()-np.dot(mu,coef))
    coeff,intercept=estimate(X,y)
    # Leave-one-annual-change-out sensitivity, not valid confidence intervals.
    jack=[]
    for i in range(len(y)):
        mask=np.arange(len(y))!=i
        if mask.sum()>=2:jack.append(estimate(X[mask],y[mask])[0])
    jack=np.asarray(jack)
    results=[]
    for j,factor in enumerate(ECONOMIC):
        lo=float(jack[:,j].min()) if len(jack) else None
        hi=float(jack[:,j].max()) if len(jack) else None
        unsafe = bool(abs(float(coeff[j])) > 5 or (lo is not None and hi is not None and max(abs(lo),abs(hi)) > 10))
        results.append({'factor':factor,'estimated_elasticity':float(coeff[j]),
                        'jackknife_min':lo,'jackknife_max':hi,
                        'n_january_observations':int(len(january)),
                        'n_annual_changes':int(len(changes)),
                        'source':'JANUARY_YEAR_OVER_YEAR_LOG_DIFFERENCE_RIDGE',
                        'status':'UNSAFE_NEEDS_OVERRIDE' if unsafe else 'EXPLORATORY_LOW_EVIDENCE',
                        'alpha':float(alpha),
                        'interpretation':'observational annual association; not causal'})
    # Report industry diagnostic, but do not use its univariate correlation as a multivariate elasticity.
    if 'log_growth_industry_share_gdp' in changes:
        v=changes['log_growth_industry_share_gdp']
        valid=v.notna()
        corr=float(np.corrcoef(v[valid],changes.loc[valid,'log_demand_growth'])[0,1]) if valid.sum()>=3 and v[valid].std()>0 else None
    else:corr=None
    report={'method':'one January per year, consecutive-year log differences, standardized two-driver ridge',
            'status':'EXPLORATORY_LOW_EVIDENCE','n_january_observations':len(january),
            'included_years':january.year.astype(int).tolist(), 'n_annual_changes':len(changes),
            'alpha':float(alpha),'intercept':intercept,
            'industry_share_gdp_growth_correlation':corr,
            'cautions':['Very few independent annual observations.','GDP and population change together and cannot be cleanly separated.',
                        'January weather and calendar shocks are not fully controlled.','Elasticities should not be treated as causal or generalizable.',
                        'January demand is representative only of January; extending elasticity to other months is an assumption.']}
    return pd.DataFrame(results),changes,report


def save_january_elasticities(df, output:Path, version:str):
    estimates,changes,summary=fit_january_elasticities(df)
    folder=Path(output)/'factor_analysis';folder.mkdir(parents=True,exist_ok=True)
    estimates.assign(dataset_version=version).to_csv(folder/'january_economic_elasticities.csv',index=False)
    changes.assign(dataset_version=version).to_csv(folder/'january_annual_changes.csv',index=False)
    summary['dataset_version']=version
    (folder/'january_elasticity_metadata.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    return {'estimates':estimates.to_dict(orient='records'),'metadata':summary}
