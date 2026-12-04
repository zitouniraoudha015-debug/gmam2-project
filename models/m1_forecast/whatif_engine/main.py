"""Command-line orchestration for TEIP What-If engine v4."""
import argparse
import json
import sys
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
import pandas as pd
from .config import INPUT,OUTPUT,VERSION,RAW_TO_DRIVER
from .data_loader import load_data
from .feature_engineering import build_climatology,transform
from .factor_registry import registry
from .model_evaluator import evaluate
from .model_trainer import fit
from .model_registry import save,load
from .factor_importance import analyze as importance_analysis
from .factor_response import analyze as response_analysis
from .factor_interactions import analyze as interaction_analysis
from .factor_stability import analyze as stability_analysis
from .scenario_simulator import simulate
from .result_exporter import ensure,export_analysis,export_scenario

def run(argv=None):
    ap=argparse.ArgumentParser(description='TEIP M1 What-If v6 (five weather factors)')
    ap.add_argument('command',choices=['validate','evaluate','train','analyze','simulate','all'])
    ap.add_argument('--input',type=Path,default=INPUT)
    ap.add_argument('--output',type=Path,default=OUTPUT)
    ap.add_argument('--scenario',type=Path)
    ap.add_argument('--year',type=int)
    ap.add_argument('--month',type=int)
    ap.add_argument('--allow-extrapolation',action='store_true')
    a=ap.parse_args(argv)
    df,version,quality=load_data(a.input)
    ensure(a.output)
    run_id='m1whatif-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+version
    quality.update({'run_id':run_id,'dataset_version':version,'model_version':VERSION,'status':'SUCCEEDED'})
    (a.output/'metadata'/'data_audit.json').write_text(json.dumps(quality,indent=2),encoding='utf-8')
    pd.DataFrame(registry(df)).to_csv(a.output/'metadata'/'factor_registry.csv',index=False)
    if a.command=='validate':print(json.dumps(quality,indent=2));return
    bundle_path=a.output/'models'/'whatif_response_model_v4.joblib'
    if a.command in ['train','evaluate','all']:
        predictions,comparison,winner=evaluate(df)
        for frame,name in [(predictions,'backtest_predictions.csv'),(comparison,'model_comparison.csv')]:
            frame.assign(run_id=run_id,dataset_version=version,model_version=VERSION).to_csv(a.output/'model_evaluation'/name,index=False)
        print('Chronological benchmark:\n'+comparison.to_string(index=False))
        if a.command=='evaluate':return
        clim=build_climatology(df)
        X=transform(df,clim)
        y=df.demand_gwh.to_numpy()/df.month.dt.days_in_month.to_numpy()
        model=fit(X,y,alpha=winner)
        bundle={'model':model,'climatology':clim,'ranges':{c:(float(df[c].min()),float(df[c].max())) for c in RAW_TO_DRIVER},'run_id':run_id,'dataset_version':version,'model_version':VERSION,'alpha':winner}
        save(bundle_path,bundle)
        (a.output/'models'/'model_manifest.json').write_text(json.dumps({'run_id':run_id,'dataset_version':version,'model_version':VERSION,'alpha':winner,'interpretation':'associational, not causal','economic_effects':'not identified','baseline':'seasonal controls + driver deviations'},indent=2))
    else:
        bundle=load(bundle_path)
        if bundle['dataset_version']!=version:raise ValueError('Dataset changed since training; retrain with: py what_if.py train')
        run_id=bundle['run_id']
    if a.command in ('train','analyze','all'):
        imp=importance_analysis(bundle['model'],df,bundle['climatology'],run_id,version)
        effects,curves=response_analysis(bundle['model'],df,bundle['climatology'],run_id,version)
        interactions=interaction_analysis(run_id,version)
        export_analysis(a.output,imp,effects,curves,interactions,run_id,version)
        detail,summary=stability_analysis(df,bundle['alpha'],run_id,version)
        detail.to_csv(a.output/'factor_analysis'/'factor_stability.csv',index=False)
        summary.to_csv(a.output/'factor_analysis'/'factor_stability_summary.csv',index=False)
        print('Factor reports:',a.output/'factor_analysis')
    if a.command in ('simulate','all'):
        if a.scenario:
            request=json.loads(a.scenario.read_text(encoding='utf-8'))
        elif a.year and a.month:request={'year':a.year,'month':a.month,'changes':{}}
        elif a.command=='all':request={'year':int(df.month.iloc[-1].year),'month':int(df.month.iloc[-1].month),'changes':{}}
        else:raise ValueError('Provide --scenario JSON or --year YYYY --month MM')
        if any(k in request for k in ('assumed_elasticities', 'structural_changes_pct')):
            raise ValueError('Economic scenario inputs are no longer supported')
        result,contrib=simulate(bundle,df,int(request['year']),int(request['month']),request.get('changes',{}),a.allow_extrapolation)
        export_scenario(a.output,result,contrib,run_id,version)
        print('Scenario:\n'+json.dumps(result,indent=2))

if __name__=='__main__':
    try:run()
    except Exception as exc:
        print(f'[M1 WhatIf] {type(exc).__name__}: {exc}',file=sys.stderr);raise SystemExit(1)
