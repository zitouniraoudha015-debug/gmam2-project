"""Validate source data, detect leakage and source limitations."""
import hashlib
import numpy as np
import pandas as pd
from .config import MIN_MONTHS
REQUIRED=['month','demand_gwh','cdd_18','hdd_18','precipitation_mm','temp_mean','heatwave_days']
LEAKED=['ctx_generation_gwh','demand_gwh_per_day','demand_lag1','demand_lag2','demand_lag12','demand_roll3']
def load_data(path):
    if not path.exists(): raise FileNotFoundError(f'Missing master file: {path}')
    df=pd.read_csv(path,encoding='utf-8-sig'); df.columns=df.columns.str.strip()
    missing=[x for x in REQUIRED if x not in df]
    if missing: raise ValueError('Missing required columns: '+', '.join(missing))
    df['month']=pd.to_datetime(df['month'].astype(str),errors='coerce').dt.to_period('M').dt.to_timestamp()
    if df.month.isna().any():raise ValueError('Invalid months')
    if df.month.duplicated().any():raise ValueError('Duplicate months')
    df=df.sort_values('month').reset_index(drop=True)
    if len(df)<MIN_MONTHS:raise ValueError(f'Need {MIN_MONTHS} monthly observations for a preliminary response model')
    if len(pd.date_range(df.month.min(),df.month.max(),freq='MS'))!=len(df):raise ValueError('Gap in monthly sequence')
    for c in REQUIRED[1:]+['covid_stringency','population','gdp_pc_constant_usd','industry_share_gdp','demand_provisional']:
        if c not in df:df[c]=np.nan if c in ('population','gdp_pc_constant_usd','industry_share_gdp') else 0.0
        df[c]=pd.to_numeric(df[c],errors='coerce')
    if df[REQUIRED[1:]].isna().any().any(): raise ValueError('Required demand and weather/calendar inputs contain missing values')
    if (df.demand_gwh<=0).any():raise ValueError('Demand must be positive')
    df['covid_stringency']=df['covid_stringency'].fillna(0)
    df['demand_provisional']=df['demand_provisional'].fillna(0).astype(int)
    leakage=[]
    if 'ctx_generation_gwh' in df:
        ctx=pd.to_numeric(df.ctx_generation_gwh,errors='coerce')
        if np.allclose(ctx,df.demand_gwh,equal_nan=False):leakage.append('ctx_generation_gwh equals demand_gwh exactly')
    quality=[]
    for col in ['population','gdp_pc_constant_usd','industry_share_gdp']:
        if df[col].notna().any():
            n=int(df.groupby(df.month.dt.year)[col].nunique().max())
            quality.append({'factor':col,'distinct_total':int(df[col].nunique()),'max_distinct_per_year':n,'identification':'INSUFFICIENT_ANNUAL_VARIATION' if df[col].nunique()<10 else 'REVIEW'})
    digest=hashlib.sha256(path.read_bytes()).hexdigest()[:12]
    return df,digest,{'rows':len(df),'first':df.month.min().strftime('%Y-%m'),'last':df.month.max().strftime('%Y-%m'),'provisional_months':int(df.demand_provisional.sum()),'leakage_warnings':leakage,'economic_identifiability':quality,'leakage_excluded':LEAKED}
