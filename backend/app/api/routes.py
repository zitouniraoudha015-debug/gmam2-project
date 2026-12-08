from fastapi import APIRouter,HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field, StringConstraints
from typing import Annotated, Literal
from pathlib import Path
import csv
from backend.app.services import catalog as db
from backend.app.services import data_inventory
from backend.app.services.assistant_chat import AssistantUnavailable, answer_question, stream_answer

router=APIRouter(prefix='/api/v1')

class WhatIfRequest(BaseModel):
    horizon:int=Field(default=12,ge=1,le=12)
    temperature_delta_c:float=Field(default=0,ge=-3,le=5)
    gdp_growth_pct:float=Field(default=3,ge=-2,le=8)
    efficiency_pct:float=Field(default=0,ge=0,le=10)
class ScenarioRequest(BaseModel):
    target_year:int=Field(default=2035,ge=2027,le=2050)
    budget:float=Field(gt=0)
    co2_reduction_pct:float=Field(ge=0,le=100)
    min_renewables_pct:float=Field(ge=0,le=100)
    import_cap_pct:float=Field(ge=0,le=100)
class ChatHistoryTurn(BaseModel):
    role: Literal["user", "assistant"]
    text: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]


class ChatRequest(BaseModel):
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]
    run_id: str | None = None
    history: list[ChatHistoryTurn] = Field(default_factory=list, max_length=6)


class ReportRequest(BaseModel):
    title:str=Field(min_length=1,max_length=180)
    run_id:str
    sections:list[str]=Field(default_factory=lambda:['Summary','Provenance'])

@router.get('/health')
def health():return {'status':'ok','mode':'real-m1-m2-m3-m4','storage':'csv-json'}
@router.get('/metadata')
def metadata():return {'dataset_version':db.VERSION,'demo':True,'message':'M1 uses observed CSV and trained models; M2 serves saved detector and fusion outputs; M3 has real CSV endpoints; the legacy /anomalies and /dashboard endpoints remain synthetic','model_versions':{'M1':'SARIMAX v1 + WhatIf v4','M2':'IF + robust STL + robust Z, fusion v1.0.0','M3':'Country Profiler + Country Similarity + Dynamic Benchmark','M4':'integration-pending'},'windows':{'monthly':'2020-01 to 2026-06','annual':'2000 to 2025'}}
@router.get('/dashboard')
def dashboard(country:str='TUN',year:int=2025):
    items=db.read_csv('energy_monthly_demo.csv'); values=[float(x['demand_gwh']) for x in items if x['month'].startswith(str(year))]
    return {'demo':True,'country':country,'year':year,'kpis':{'annual_demand_twh':round(sum(values)/1000,2) if values else None,'anomaly_count':len(db.read_csv('anomalies_demo.csv')),'balance_residual_pct':None,'renewable_share_pct':None},'demand':items,'mix':db.read_csv('energy_mix_demo.csv'),'balance':db.read_csv('energy_balance_demo.csv')[0],'countries':db.read_csv('country_benchmark_demo.csv'),'scenarios':db.read_csv('scenario_demo.csv'),'message':'Synthetic data: KPIs are not measured Tunisia statistics.'}
@router.get('/demo/scenarios')
def demo_scenarios():
    return {'demo': True, 'items': db.read_csv('scenario_demo.csv'),
            'message': 'Visual design examples only. No optimizer has been executed.'}

@router.get('/demo/balance')
def demo_balance():
    return {'demo': True, 'item': db.read_csv('energy_balance_demo.csv')[0]}

@router.get('/anomalies')
def anomalies(severity:str|None=None,country:str='TUN',run_id:str|None=None):
    rows=db.read_csv('anomalies_demo.csv');return {'demo':True,'items':[r for r in rows if not severity or r['severity']==severity],'message':'Synthetic alerts. Not operational diagnosis.'}
@router.get('/countries')
def countries():return {'demo':True,'items':db.read_csv('country_benchmark_demo.csv')}
@router.get('/compare')
def compare(target:str='TUN',metric_family:str='structure',run_id:str|None=None):
    return {'demo':True,'target':target,'metric_family':metric_family,'ranking':db.read_csv('country_benchmark_demo.csv'),'message':'Illustrative benchmark values, not verified country references.'}
@router.post('/scenarios')
def scenarios(body:ScenarioRequest):
    run=db.manifest('M4_OPTIMIZATION','NEEDS_INPUT',body.model_dump(),message='Requires real technology_assumptions.csv, M1 demand_pathways.csv, and M3 VERIFIED country references.')
    return {'run':run,'message':run['message']}
@router.get('/scenarios/{run_id}')
def get_scenario(run_id:str):
    run=db.run_by_id(run_id)
    if not run:raise HTTPException(404,'Run not found')
    return run
@router.get('/data-catalog')
def data_catalog():
    try:
        return data_inventory.inventory()
    except OSError as exc:
        raise HTTPException(503, "The project data inventory is unavailable.") from exc


@router.get('/data-catalog/preview')
def data_catalog_preview(path: str):
    try:
        return data_inventory.preview_csv(path)
    except OSError as exc:
        raise HTTPException(404, "CSV preview is unavailable for this file.") from exc
    except csv.Error as exc:
        raise HTTPException(422, "This CSV could not be parsed for preview.") from exc


@router.get('/datasets')
def datasets():return {'items':db.datasets(),'demo':True}
@router.get('/runs')
def runs():return {'items':db.runs()}
@router.get('/runs/{run_id}')
def get_run(run_id:str):
    run=db.run_by_id(run_id)
    if not run:raise HTTPException(404,'Run not found')
    return run
@router.post('/runs')
def start_run(model:Literal['M1','M2','M3','M4']):
    run=db.manifest(model,'NEEDS_INPUT',message='Real model implementation and validated datasets are not connected.')
    return run
@router.post("/assistant/chat")
def chat(body: ChatRequest):
    run = db.run_by_id(body.run_id) if body.run_id else None
    if body.run_id and run is None:
        raise HTTPException(404, "Unknown run ID")

    from backend.app.services import assistant

    try:
        return assistant.answer(body.question)
    except assistant.AssistantUnavailable as exc:
        raise HTTPException(503, str(exc)) from exc
    except assistant.AssistantFailed as exc:
        raise HTTPException(502, str(exc)) from exc
@router.post("/assistant/chat/stream")
def chat_stream(body: ChatRequest):
    if body.run_id and db.run_by_id(body.run_id) is None:
        raise HTTPException(404, "Unknown run ID")

    return StreamingResponse(
        stream_answer(body.question, [turn.model_dump() for turn in body.history]),
        media_type="application/x-ndjson",
        headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"},
    )
@router.post('/report')
def report(body:ReportRequest):
    run=db.run_by_id(body.run_id)
    if not run:raise HTTPException(404,'Choose an existing run ID')
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    import uuid
    db.REPORTS.mkdir(exist_ok=True,parents=True)
    id='REPORT-'+uuid.uuid4().hex[:10]
    path=db.REPORTS/f'{id}.pdf'
    c=canvas.Canvas(str(path),pagesize=A4)
    c.setFont('Helvetica-Bold',16);c.drawString(55,790,'TEIP - DEMO REPORT')
    c.setFont('Helvetica',11)
    for i,line in enumerate([body.title,'SYNTHETIC DEMONSTRATION - NOT A SCIENTIFIC REPORT',f"Run: {run['run_id']}",f"Dataset: {run['dataset_version']}",f"Model: {run['model']} / {run['model_version']}",f"Status: {run['status']}",'No verified source citations available in this demo.']):c.drawString(55,750-28*i,line[:95])
    c.save()
    return {'report_id':id,'download_url':f'/api/v1/reports/{id}/download','demo':True}
@router.get('/reports')
def reports():return {'items':[{'report_id':p.stem,'filename':p.name,'demo':True} for p in db.REPORTS.glob('*.pdf')]}
@router.get('/reports/{report_id}/download')
def download(report_id:str):
    if not report_id.startswith('REPORT-') or '/' in report_id or '..' in report_id:raise HTTPException(400,'Invalid ID')
    path=db.REPORTS/f'{report_id}.pdf'
    if not path.is_file():raise HTTPException(404,'Report not found')
    return FileResponse(path,media_type='application/pdf',filename=path.name)
