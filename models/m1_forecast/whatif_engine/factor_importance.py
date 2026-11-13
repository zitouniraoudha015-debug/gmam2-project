"""Incremental importance beyond the month-of-year seasonal baseline."""
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error
from .config import GROUPS,FEATURES
from .feature_engineering import transform

def analyze(model,df,climatology,run_id,version,repeats=15):
    X=transform(df,climatology); y=df.demand_gwh.to_numpy()/df.month.dt.days_in_month.to_numpy()
    rng=np.random.default_rng(42)
    base=mean_absolute_error(y,model.predict(X))
    rows=[]
    for group,cols in GROUPS.items():
        losses=[]
        for _ in range(repeats):
            # Permute within calendar-month strata to avoid seasonality-mixing artifacts.
            xp=X.copy()
            for m,idx in df.groupby(df.month.dt.month).groups.items():
                ids=list(idx); perm=rng.permutation(ids)
                for c in cols:xp.loc[ids,c]=X.loc[perm,c].to_numpy()
            losses.append(float(mean_absolute_error(y,model.predict(xp))-base))
        rows.append(dict(factor_group=group,incremental_mae_gwh_day=float(np.mean(losses)),incremental_mae_gwh_month_approx=float(np.mean(losses)*30.44),sd_importance=float(np.std(losses)),test_type='in_sample_within_month_permutation',run_id=run_id,dataset_version=version))
    out=pd.DataFrame(rows)
    # Deliberately do not report normalized percentages when weak/negative importance dominates.
    out['interpretation']=np.where(out.incremental_mae_gwh_day>0,'MODEL_USES_GROUP','NO_DEMONSTRATED_INCREMENTAL_RELIANCE')
    return out.sort_values('incremental_mae_gwh_day',ascending=False)
