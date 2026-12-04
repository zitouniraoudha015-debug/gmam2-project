"""Persist all artifacts under fixed TEIP M1 model outputs."""
import json
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def ensure(out):
    for d in ('models','factor_analysis','model_evaluation','scenarios','figures','metadata'):(out/d).mkdir(parents=True,exist_ok=True)
def export_analysis(out,importance,effects,curves,interactions,run_id,version):
    ensure(out); target=out/'factor_analysis'
    for name,table in [('factor_importance.csv',importance),('factor_effects.csv',effects),('factor_response_curves.csv',curves),('factor_interactions.csv',interactions)]:table.to_csv(target/name,index=False)
    t=importance.sort_values('incremental_mae_gwh_month_approx');fig,ax=plt.subplots(figsize=(9,4.4));ax.barh(t.factor_group,t.incremental_mae_gwh_month_approx);ax.set_xlabel('Approx. change in fit MAE (GWh/month)');ax.set_title('Conditional model reliance beyond month-of-year');fig.tight_layout();fig.savefig(out/'figures'/'factor_importance_v4.png',dpi=145);plt.close(fig)
    for factor in ('temp_mean','cdd_18','hdd_18','heatwave_days','precipitation_mm'):
        sub=curves[curves.factor==factor];fig,ax=plt.subplots(figsize=(7,4));ax.plot(sub.factor_value,sub.average_delta_gwh,'-o');ax.axhline(0,ls='--',color='gray');ax.set(xlabel=f'{factor} departure from calendar-month mean',ylabel='Average predicted difference (GWh)',title=f'{factor}: model response (not causal)');fig.tight_layout();fig.savefig(out/'figures'/f'{factor}_response_v4.png',dpi=145);plt.close(fig)
def export_scenario(out,results,contributions,run_id,version):
    ensure(out)
    extra={'run_id':run_id,'dataset_version':version,'model_version':'m1-whatif-v4.0','status':'SUCCEEDED'}
    pd.DataFrame([{**results,**extra,'applied_changes':json.dumps(results['applied_changes']),'warnings':json.dumps(results['warnings']),'structural_changes_pct':json.dumps(results.get('structural_changes_pct',{})),'assumed_elasticities':json.dumps(results.get('assumed_elasticities',{}))}]).to_csv(out/'scenarios'/'whatif_scenario_results.csv',index=False)
    contributions.assign(**extra).to_csv(out/'scenarios'/'whatif_contributions.csv',index=False)
    (out/'scenarios'/'scenario_assumptions.json').write_text(json.dumps({**results,**extra},indent=2,default=str),encoding='utf-8')
