"""Expanding-origin backtest against month-of-year baseline without calendar leakage."""
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error
from .feature_engineering import build_climatology,transform
from .model_trainer import fit
from .config import FEATURES

def evaluate(df,alphas=(0.1,1.0,3.0,10.0,20.0),test_months=12,step=6,min_train=36):
    origins=list(range(min_train,len(df)-test_months+1,step))
    if len(df)-test_months not in origins: origins.append(len(df)-test_months)
    preds=[]
    for origin in sorted(set(origins)):
        tr=df.iloc[:origin].copy();te=df.iloc[origin:origin+test_months].copy()
        cl=build_climatology(tr)
        Xtr=transform(tr,cl); Xte=transform(te,cl)
        # Evaluate demand per calendar day so month length is handled explicitly.
        ytr=tr.demand_gwh.to_numpy()/tr.month.dt.days_in_month.to_numpy()
        actual=te.demand_gwh.to_numpy()
        base=te.month.dt.month.map(tr.assign(dpd=ytr).groupby(tr.month.dt.month).dpd.mean()).to_numpy()*te.month.dt.days_in_month.to_numpy()
        for i,(dt,act,b) in enumerate(zip(te.month,actual,base)):
            preds.append(dict(origin=tr.month.iloc[-1].strftime('%Y-%m'),month=dt.strftime('%Y-%m'),method='seasonal_mean',alpha=None,actual_gwh=act,predicted_gwh=b,abs_error=abs(act-b)))
        for alpha in alphas:
            model=fit(Xtr,ytr,alpha)
            predicted=model.predict(Xte[FEATURES])*te.month.dt.days_in_month.to_numpy()
            for dt,act,pr in zip(te.month,actual,predicted):
                preds.append(dict(origin=tr.month.iloc[-1].strftime('%Y-%m'),month=dt.strftime('%Y-%m'),method='ridge_response',alpha=alpha,actual_gwh=act,predicted_gwh=pr,abs_error=abs(act-pr)))
    pred=pd.DataFrame(preds)
    grouped=pred.groupby(['method','alpha'],dropna=False).agg(n_folds=('abs_error','size'),mae_gwh=('abs_error','mean')).reset_index()
    # same origins and months for all comparisons, so MAE is comparable
    season=float(grouped.loc[grouped.method=='seasonal_mean','mae_gwh'].iloc[0]);grouped['mae_vs_seasonal']=grouped.mae_gwh/season if season>0 else np.nan
    candidates=grouped[grouped.method=='ridge_response'].sort_values('mae_gwh')
    winner=float(candidates.iloc[0].alpha)
    return pred,grouped,winner
