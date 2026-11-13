"""Production-data M1 only. Other prototype models remain labelled synthetic."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Any
from models.m1_forecast import pipeline

router = APIRouter(prefix='/api/v1', tags=['M1 Real Data'])

class ForecastRun(BaseModel):
    year: int = Field(ge=2020, le=2100)
    month: int = Field(ge=1, le=12)

class WhatIfRun(ForecastRun):
    class Config:
        extra = 'forbid'  # reject old assumed_elasticities or structural_changes_pct keys

    changes: dict[str, float] = Field(default_factory=dict)
    allow_extrapolation: bool = False

def execute(fn, *args, **kwargs) -> dict[str, Any]:
    try:
        return fn(*args, **kwargs)
    except (FileNotFoundError, ValueError, KeyError) as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

@router.get('/forecast/history')
def forecast_history():return execute(pipeline.history)

@router.get('/forecast')
def forecast_initial():return execute(pipeline.history)

@router.get('/forecast/latest')
def forecast_latest():return execute(pipeline.latest_forecast)

@router.post('/forecast/run')
def forecast_run(body: ForecastRun):return execute(pipeline.run_forecast, body.year, body.month)

@router.get('/whatif/factors')
def whatif_factors():return execute(pipeline.factors)

@router.get('/whatif/baseline')
def whatif_baseline(year: int, month: int):return execute(pipeline.factor_baseline, year, month)

@router.post('/whatif')
def whatif_run(body: WhatIfRun):
    return execute(pipeline.run_whatif, body.year, body.month, body.changes,
                   allow_extrapolation=body.allow_extrapolation)
