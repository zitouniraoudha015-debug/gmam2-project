"""M2 anomaly detection: read-only analytics over saved outputs + one fusion refresh."""
from fastapi import APIRouter, HTTPException, Query, Response, status
from models.m2_anomalies import pipeline, runs

router = APIRouter(prefix='/api/v1/m2', tags=['M2 Anomaly Detection'])


def _bad_request(exc: Exception) -> HTTPException:
    return HTTPException(status_code=400, detail=str(exc))


@router.get('/status')
def run_status():
    return pipeline.status()


@router.get('/overview')
def overview():
    result = pipeline.overview()
    if not result['available']:
        raise HTTPException(status_code=404, detail='M2 fusion outputs not available. See M2 status.')
    return result


@router.get('/series/{name}')
def get_series(name: str):
    try:
        result = pipeline.series(name)
    except ValueError as exc:
        raise _bad_request(exc) from exc
    if not result['available']:
        raise HTTPException(status_code=404, detail=f'M2 series {name} not available. See M2 status.')
    return result


@router.get('/diagnostics')
def diagnostics(series: str | None = None, final_status: str | None = None,
                priority: int | None = Query(None, ge=1, le=3), limit: int = Query(500, ge=1, le=2000)):
    try:
        result = pipeline.diagnostics(series, final_status, priority, limit)
    except ValueError as exc:
        raise _bad_request(exc) from exc
    if not result['available']:
        raise HTTPException(status_code=404, detail='M2 diagnostic list not available. See M2 status.')
    return result
from fastapi import APIRouter, HTTPException, Query, Response, status

from models.diagnostic.teip_api import router as diagnostic_router
from models.m2_anomalies import pipeline, runs

router = APIRouter(prefix="/api/v1/m2", tags=["M2 Anomaly Detection"])
router.include_router(diagnostic_router)

@router.get('/performance')
def performance():
    result = pipeline.performance()
    if not result['available']:
        raise HTTPException(status_code=404, detail='M2 detector performance tables not available.')
    return result


@router.get('/validation')
def validation_index():
    return {'demo': False, 'tables': pipeline.validation_names()}


@router.get('/validation/{name}')
def validation_table(name: str):
    try:
        return pipeline.validation_dataset(name)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get('/run')
def last_run():
    """Progress of the latest detector run (poll while status is RUNNING)."""
    return {'run': runs.latest_run()}


@router.post('/refresh', status_code=status.HTTP_200_OK)
def refresh(response: Response,
            mode: str = Query('fusion', description='fusion | detectors | full')):
    """fusion: recompute the fusion from the saved detector outputs.
    detectors: run STL (on M1 data) and robust-z on their inputs, then the fusion.
    full: also re-run the Isolation Forest (10-25 minutes). Both start in the background (202)."""
    if mode not in ('fusion', *runs.MODES):
        raise HTTPException(status_code=422, detail=f"mode must be one of: fusion, {', '.join(sorted(runs.MODES))}.")
    try:
        result = pipeline.refresh(mode)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    if not result['accepted']:
        raise HTTPException(status_code=409, detail='M2 refresh is already running.')
    if mode != 'fusion':
        response.status_code = status.HTTP_202_ACCEPTED
    return result
