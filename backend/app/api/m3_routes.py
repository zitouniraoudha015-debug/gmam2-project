"""M3 interactive read-only analytics + one full-pipeline refresh operation."""
from fastapi import APIRouter, HTTPException, Query, status
from models.m3_benchmark import pipeline

router = APIRouter(prefix='/api/v1/m3', tags=['M3 International Benchmark'])


@router.get('/overview')
def overview():
    return pipeline.overview(start_bootstrap=True)


@router.get('/status')
def run_status():
    return pipeline.status(start_bootstrap=True)


@router.get('/datasets/{name}')
def get_dataset(name: str, country: str | None = None, measure: str | None = None,
                indicator: str | None = None, scope: str | None = None, group: str | None = None,
                limit: int = Query(10000, ge=1, le=15000)):
    try:
        result = pipeline.dataset(name, country=country, measure=measure,
                                  indicator=indicator, scope=scope, group=group, limit=limit)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if not result['available']:
        raise HTTPException(status_code=404, detail=f'M3 result {name} not available. See M3 run status.')
    return result


@router.get('/reference-values')
def reference_values():
    """Start/end values of each reference's headline indicator, from the structured M3 input series."""
    result = pipeline.reference_values()
    if not result['available']:
        raise HTTPException(status_code=404, detail='M3 reference values not available. See M3 run status.')
    return result


@router.post('/refresh', status_code=status.HTTP_202_ACCEPTED)
def refresh_all():
    """Only user-facing execution action: rerun ALL three sections in order."""
    try:
        result = pipeline.request_refresh(reason='manual')
    except FileNotFoundError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if not result['accepted']:
        raise HTTPException(status_code=409, detail='M3 execution is already active or locked.')
    return result
