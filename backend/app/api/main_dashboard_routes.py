"""Real six-KPI Tunisia dashboard endpoints. Coexists with existing M1/M3 routes."""
from fastapi import APIRouter, HTTPException, Query
from models.main_dashboard import pipeline

router = APIRouter(prefix='/api/v1/main-dashboard', tags=['Main dashboard'])


def _safe(call):
    try:
        return call()
    except FileNotFoundError as e:
        raise HTTPException(status_code=424, detail=str(e)) from e
    except (ValueError, KeyError, RuntimeError) as e:
        raise HTTPException(status_code=422, detail=f'Main dashboard data processing failed: {e}') from e


@router.get('/status')
def status():
    return pipeline.status()


@router.get('/data')
def data():
    return _safe(pipeline.dataset)


@router.get('/kpis')
def kpis():
    return _safe(lambda: {k: v for k, v in pipeline.dataset().items() if k != 'extras'})


@router.get('/panel')
def panel(start: int | None = Query(None, ge=2000, le=2100),
          end: int | None = Query(None, ge=2000, le=2100)):
    if start is not None and end is not None and start > end:
        raise HTTPException(422, detail='start must not exceed end')
    return _safe(lambda: {'items': pipeline.panel_rows(start, end), 'provenance': pipeline.status()})


@router.post('/refresh')
def refresh():
    """Explicit user-triggered rebuild if underlying source CSVs were edited."""
    return _safe(lambda: pipeline.run(force=True))
