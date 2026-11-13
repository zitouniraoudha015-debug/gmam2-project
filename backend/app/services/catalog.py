"""File-only catalog. DEMO inputs are synthetic and never represented as observed."""
from pathlib import Path
import csv,json,os,uuid,datetime
ROOT=Path(__file__).resolve().parents[3]
DATA=ROOT/'data'/'validated'
RUNS=ROOT/'artifacts'/'runs'
REPORTS=ROOT/'artifacts'/'reports'
VERSION=os.getenv('TEIP_DATASET_VERSION','demo-v0.1')

def read_csv(name):
    allowed={'energy_monthly_demo.csv','country_benchmark_demo.csv','anomalies_demo.csv','energy_mix_demo.csv','energy_balance_demo.csv','forecast_metrics_demo.csv','scenario_demo.csv'}
    if name not in allowed: raise ValueError('Unsupported dataset')
    with (DATA/name).open(newline='', encoding='utf-8') as f: return list(csv.DictReader(f))

def manifest(kind,status,params=None,outputs=None,message=None):
    RUNS.mkdir(parents=True,exist_ok=True)
    rid=f'DEMO-{datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S")}-{uuid.uuid4().hex[:8]}'
    obj={'run_id':rid,'model':kind,'status':status,'dataset_version':VERSION,'model_version':'demo-scaffold','created_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'demo':True,'parameters':params or {},'artifacts':outputs or [],'message':message}
    target=RUNS/f'{rid}.json';temp=target.with_suffix('.tmp');temp.write_text(json.dumps(obj,indent=2));temp.replace(target)
    return obj

def runs():
    result=[]
    for p in sorted(RUNS.glob('*.json'),reverse=True):
        try: result.append(json.loads(p.read_text()))
        except (ValueError,OSError): continue
    return result[:100]

def run_by_id(rid):
    for item in runs():
        if item['run_id']==rid: return item
    return None

def datasets():
    return [{'name':p.name,'rows':len(read_csv(p.name)),'version':VERSION,'status':'DEMO','source':'Synthetic sample'} for p in sorted(DATA.glob('*.csv'))]
