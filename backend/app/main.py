from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api.routes import router
from backend.app.api.m1_routes import router as m1_router
from backend.app.api.m2_routes import router as m2_router
from backend.app.api.m3_routes import router as m3_router
from backend.app.api.main_dashboard_routes import router as main_dashboard_router
from backend.app.api.m4_routes import router as m4_router
from backend.app.api.report_generation_routes import router as report_generation_router
app=FastAPI(title='TEIP Energy Intelligence API',version='0.1.0',description='CSV-based platform: real M1 forecast and What-If; M2 reads real saved detector/fusion outputs; M4 runs the real optimization engine; M3 reads real model outputs.')
app.add_middleware(CORSMiddleware,allow_origins=['http://localhost:5173','http://127.0.0.1:5173'],allow_credentials=False,allow_methods=['GET','POST','DELETE'],allow_headers=['*'])
app.include_router(router)
app.include_router(m1_router)
app.include_router(m2_router)
app.include_router(m3_router)
app.include_router(main_dashboard_router)
app.include_router(m4_router)
app.include_router(report_generation_router)

@app.on_event("startup")
def initialize_m3_once():
    """Run M3 once in the background when initial core outputs are missing."""
    from models.m3_benchmark.pipeline import ensure_initialized
    ensure_initialized()
