"""M2 anomaly detection: read-only analytics over saved outputs + one fusion refresh."""
from fastapi import APIRouter, HTTPException, Query, status
from models.m2_anomalies import pipeline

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


@router.post('/refresh', status_code=status.HTTP_200_OK)
def refresh():
    """Recompute the fusion from saved detector outputs. Does not re-run the detectors."""
    try:
        result = pipeline.refresh()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    if not result['accepted']:
        raise HTTPException(status_code=409, detail='M2 refresh is already running.')
    return result
