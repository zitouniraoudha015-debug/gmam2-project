"""Tunisia Energy KPIs API.

Run from the repository root:  uvicorn backend.app.main:app --reload
Docs:                          http://localhost:8000/docs
"""
from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from . import data
from .schemas import Extras, Health, Kpi, KpiList, PanelRow, Peer

app = FastAPI(
    title="Tunisia Energy KPIs API",
    version="1.0.0",
    description="Six KPIs of Tunisia's electricity system, 2000-2025, plus the annual panel behind them.",
)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["GET"], allow_headers=["*"])


@app.get("/api/health", response_model=Health, tags=["meta"])
def health() -> Health:
    s = data.summary()
    return Health(status="ok", years=f"{s['years'][0]}-{s['years'][-1]}", kpis=len(s["kpis"]))


@app.get("/api/kpis", response_model=KpiList, tags=["kpis"])
def list_kpis() -> KpiList:
    """All six KPIs with definitions, change figures and one value per year."""
    s = data.summary()
    return KpiList(years=s["years"], kpis=s["kpis"])


@app.get("/api/kpis/{kpi_id}", response_model=Kpi, tags=["kpis"])
def get_kpi(kpi_id: str) -> Kpi:
    for k in data.summary()["kpis"]:
        if k["id"] == kpi_id:
            return Kpi(**k)
    raise HTTPException(404, f"Unknown KPI '{kpi_id}'. Known: {[k['id'] for k in data.summary()['kpis']]}")


@app.get("/api/extras", response_model=Extras, tags=["kpis"])
def extras() -> Extras:
    """Series behind the non-line charts: GDP vs demand path, renewables by source, peer ranking."""
    return Extras(**data.summary()["extras"])


@app.get("/api/peers", response_model=list[Peer], tags=["kpis"])
def peers() -> list[Peer]:
    """Carbon intensity of Tunisia and 12 comparator countries (latest year), lowest first."""
    return [Peer(**p) for p in sorted(data.summary()["extras"]["peers"], key=lambda p: p["value"])]


@app.get("/api/panel", response_model=list[PanelRow], tags=["data"])
def panel(start: int = Query(2000, ge=2000, le=2025), end: int = Query(2025, ge=2000, le=2025)) -> list[PanelRow]:
    """The annual data table behind the KPIs, filtered by year range."""
    if start > end:
        raise HTTPException(422, "start must be <= end")
    df = data.panel()
    return [PanelRow(**r) for r in df[(df.year >= start) & (df.year <= end)].to_dict("records")]


# Serve the built React app from the same server when it exists (single deployable).
_dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if _dist.exists():
    app.mount("/", StaticFiles(directory=_dist, html=True), name="web")
