"""Expand-window estimates of driver-response stability (descriptive, not causal)."""
import numpy as np
import pandas as pd
from .model_trainer import fit
from .feature_engineering import build_climatology,transform
from .config import GROUPS

def analyze(df,alpha,run_id,version):
    rows=[]
    # Expanding windows leave calendar controls and month anomalies re-estimated in the past only.
    for n in sorted(set([48,60,72,len(df)])):
        if n>len(df):continue
        tr=df.iloc[:n].copy();cl=build_climatology(tr)
        X=transform(tr,cl); y=tr.demand_gwh.to_numpy()/tr.month.dt.days_in_month.to_numpy()
        m=fit(X,y,alpha=alpha)
        # Compare one standardized feature +1 original unit, by feature, at 12 month-average contexts.
        for group,cols in GROUPS.items():
            # Group signatures from last available 12 months, scaled to 30.44-day month.
            src=X.iloc[-12:].copy(); altered=src.copy()
            for feature in cols:
                step=10.0 if feature in ('cooling_anomaly','heating_anomaly','rain_anomaly','cooling_excess') else 1.0
                altered[feature]+=step
            effect=float(np.mean(m.predict(altered)-m.predict(src))*30.44)
            rows.append(dict(factor_group=group,training_months=n,combined_probe_delta_gwh=effect,probe_description='10 units for CDD/HDD/rain; +1 degree temp mean or heatwave day',run_id=run_id,dataset_version=version))
    out=pd.DataFrame(rows)
    summary=out.groupby('factor_group').combined_probe_delta_gwh.agg(['min','max','mean']).reset_index()
    summary['sign_stable']=(summary['min']*summary['max']>0)
    return out,summary
