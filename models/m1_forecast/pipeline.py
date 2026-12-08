"""TEIP M1 application adapter: CSV history -> ensemble_v2 -> v4 scenario.

All inputs/outputs live under TEIP/data. Importable from FastAPI and standalone.
No synthetic numbers. No DB. No model fitting inside the frontend.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(os.getenv('TEIP_ROOT', str(Path(__file__).resolve().parents[2])))
INPUT = ROOT / 'data' / 'models_input' / 'm1' / 'master_monthly.csv'
OUTPUT = ROOT / 'data' / 'models_output' / 'm1'
RUNS = OUTPUT / 'app_runs'
_LOCK = threading.RLock()
MAX_FORECAST_MONTHS = 60


def _jsonable(value: Any) -> Any:
    if isinstance(value, dict): return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)): return [_jsonable(v) for v in value]
    if isinstance(value, (np.integer,)): return int(value)
    if isinstance(value, (np.floating,)): return float(value) if np.isfinite(value) else None
    if isinstance(value, (pd.Timestamp, pd.Period)): return str(value)
    if isinstance(value, float) and not np.isfinite(value): return None
    return value


def _atomic_json(path: Path, payload: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + '.' + uuid.uuid4().hex[:8] + '.tmp')
    temp.write_text(json.dumps(_jsonable(payload), indent=2, allow_nan=False), encoding='utf-8')
    os.replace(temp, path)


def _atomic_csv(path: Path, rows: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows: raise ValueError('Cannot write an empty series')
    temp = path.with_name(path.name + '.' + uuid.uuid4().hex[:8] + '.tmp')
    with temp.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    os.replace(temp, path)


def _run_id(prefix: str) -> str:
    return prefix + '-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S') + '-' + uuid.uuid4().hex[:8]


def _series():
    from .model import read_data
    return read_data(INPUT, None, 'demand_gwh')


def _date_to_horizon(series: pd.Series, year: int, month: int) -> int:
    if not (2020 <= year <= 2100 and 1 <= month <= 12):
        raise ValueError('Invalid target year or month')
    requested = pd.Period(year=year, month=month, freq='M')
    difference = requested.ordinal - series.index[-1].ordinal
    if difference < 1:
        raise ValueError(f'Target month must be after latest observation {series.index[-1]}')
    if difference > MAX_FORECAST_MONTHS:
        raise ValueError(f'Target beyond {MAX_FORECAST_MONTHS} months; select a nearer date')
    return difference


def _history_rows(series: pd.Series) -> list[dict]:
    return [{'month': str(m), 'demand_gwh': float(v), 'forecast_gwh': None,
             'lower_80': None, 'upper_80': None, 'lower_95': None, 'upper_95': None,
             'is_forecast': False} for m, v in series.items()]


def history() -> dict:
    series = _series()
    rows = _history_rows(series)
    return {'demo': False, 'data_source': 'master_monthly.csv', 'last_observed_month': str(series.index[-1]),
            'first_observed_month': str(series.index[0]), 'points': rows, 'n_observations': len(rows)}


def run_forecast(year: int, month: int, *, publish: bool = True) -> dict:
    """Call the supplied ensemble_v2 and publish entire history + horizon.

    Model components are fitted by model.future_forecast. Empirical intervals
    are not independently calibrated.
    """
    from .model import future_forecast
    with _LOCK:
        series = _series()
        horizon = _date_to_horizon(series, year, month)
        forecast, fitted, spec = future_forecast(series, horizon, False)
        run_id = _run_id('M1-FC')
        future_rows = []
        for r in forecast.to_dict(orient='records'):
            future_rows.append({'month': str(r['month']), 'demand_gwh': None,
                                'forecast_gwh': float(r['forecast_gwh']),
                                'lower_80': float(r['lower_80']), 'upper_80': float(r['upper_80']),
                                'lower_95': float(r['lower_95']), 'upper_95': float(r['upper_95']),
                                'is_forecast': True})
        model_rows = [{**r, 'run_id': run_id, 'dataset_version': 'local_csv',
                       'model_version': 'ensemble_v2', 'status': 'SUCCEEDED'}
                      for r in forecast.to_dict(orient='records')]
        points = _history_rows(series) + future_rows
        result = {'run_id': run_id, 'status': 'SUCCEEDED', 'model_version': 'ensemble_v2',
                  'demo': False, 'target_month': f'{year:04d}-{month:02d}',
                  'last_observed_month': str(series.index[-1]), 'horizon': horizon,
                  'target_forecast_gwh': future_rows[-1]['forecast_gwh'],
                  'points': points, 'interval_note': 'Empirical rolling-backtest intervals; not independently calibrated. Horizons beyond 12 months reuse the 12-month neighbourhood. Without sufficient backtest data, placeholder bands are used.',
                  'model_spec': {**spec, 'order': list(spec['order']), 'seasonal_order': list(spec['seasonal_order'])},
                  'forecast_assumptions': 'Weather climatology, estimated religious calendar, trend population/GDP projections when exogenous inputs are available.'}
        if publish:
            run_dir = RUNS / run_id
            _atomic_csv(run_dir / 'forecast_monthly_tunisia.csv', model_rows)
            _atomic_csv(run_dir / 'forecast_chart.csv', points)
            _atomic_csv(OUTPUT / 'app_forecast_monthly_tunisia.csv', model_rows)
            _atomic_csv(OUTPUT / 'forecast_chart.csv', points)
            _atomic_json(run_dir / 'run_manifest.json', {k:v for k,v in result.items() if k != 'points'})
            _atomic_json(OUTPUT / 'app_forecast_latest.json', {k:v for k,v in result.items() if k != 'points'})
        return result


def latest_forecast() -> dict:
    manifest = OUTPUT / 'app_forecast_latest.json'
    chart = OUTPUT / 'forecast_chart.csv'
    if not manifest.is_file() or not chart.is_file():
        return {**history(), 'run_id': None, 'status': 'HISTORY_ONLY', 'target_month': None, 'horizon': 0}
    result = json.loads(manifest.read_text(encoding='utf-8'))
    if result.get('model_version') != 'ensemble_v2':
        return {**history(), 'run_id': None, 'status': 'HISTORY_ONLY', 'target_month': None, 'horizon': 0}
    rows = pd.read_csv(chart).replace({np.nan: None}).to_dict(orient='records')
    result['points'] = rows
    result['demo'] = False
    return result


def _v4_model_bundle(df, data_version: str):
    from .whatif_engine.model_registry import load
    from .whatif_engine.main import run as v4_run
    model_path = OUTPUT / 'models' / 'whatif_response_model_v4.joblib'
    stale = True
    if model_path.is_file():
        bundle = load(model_path)
        stale = bundle.get('dataset_version') != data_version
    if stale:
        # Actual v4 trainer, not a replacement toy formula.
        v4_run(['train', '--input', str(INPUT), '--output', str(OUTPUT)])
    return load(model_path)


# Factor definitions reflect columns in master_monthly.csv. The heatwave
# threshold/definition is source-dependent and is not inferred from column name.
FACTOR_DETAILS = {
    'temp_mean': ('Mean temperature', 'Average of daily mean air temperature across the month; degrees Celsius.', 'Monthly average (°C)', False),
    'cdd_18': ('Cooling degree days (18°C)', 'Monthly sum of max(daily mean temperature minus 18°C, 0). Correlated with temperature and heatwaves.', 'Monthly CDD (°C-days)', False),
    'hdd_18': ('Heating degree days (18°C)', 'Monthly sum of max(18°C minus daily mean temperature, 0). Correlated with temperature.', 'Monthly HDD (°C-days)', False),
    'heatwave_days': ('Heatwave days', 'Count of days flagged as heatwave days in the source dataset; confirm its source threshold before physical interpretation.', 'Days in month (integer)', True),
    'precipitation_mm': ('Monthly rainfall', 'Total monthly precipitation in millimeters, not an average daily amount.', 'Monthly total (mm)', False),
}


def factors() -> dict:
    from .whatif_engine.data_loader import load_data
    from .whatif_engine.factor_registry import registry
    frame, version, _ = load_data(INPUT)
    entries = registry(frame)
    for item in entries:
        label, description, display_unit, integer = FACTOR_DETAILS[item['factor']]
        item.update(label=label, description=description, display_unit=display_unit,
                    integer=integer, scenario_role='conditional_association')
    return {'demo': False, 'model_version': 'm1-whatif-weather',
            'dataset_version': version, 'factors': entries,
            'limitations': 'Five weather factors. Monthly observational associations, not causal effects.'}


def factor_baseline(year: int, month: int) -> dict:
    """Expose the *same exact model baseline* with provenance and support ranges.

    Future values are historical same-calendar-month climate averages, NOT a
    meteorological forecast. Fractional heatwave-day baseline is valid as an
    average only; selectable scenario values must be integers.
    """
    from .whatif_engine.data_loader import load_data
    from .whatif_engine.feature_engineering import build_climatology
    from .whatif_engine.baseline_builder import baseline
    from .whatif_engine.config import SCENARIO_FACTORS
    if not 1 <= month <= 12 or not 2020 <= year <= 2100:
        raise ValueError('Invalid month/year')
    df, version, _ = load_data(INPUT)
    row, source = baseline(df, build_climatology(df), year, month)
    values = {f: float(row[f].iloc[0]) for f in SCENARIO_FACTORS}
    observed = df[df.month.dt.month == month]
    reference_months = observed['month'].dt.strftime('%Y-%m').tolist()
    distribution = {}
    for f in SCENARIO_FACTORS:
        x = pd.to_numeric(observed[f], errors='coerce').dropna()
        distribution[f] = {
            'min': float(x.min()), 'max': float(x.max()),
            'mean': float(x.mean()), 'median': float(x.median()),
            'count': int(len(x)),
            'default_edit_value': int(round(values[f])) if f == 'heatwave_days' else values[f],
        }
    is_historical = source == 'HISTORICAL_OBSERVED_WEATHER'
    return {'year': year, 'month': month, 'source': source,
            'source_label': ('Recorded historical weather for selected month' if is_historical
                             else 'Same-month historical averages; not a forecast for selected year'),
            'values': values, 'month_support': distribution,
            'reference_months': reference_months, 'n_reference_months': len(reference_months),
            'dataset_version': version, 'demo': False}


def run_whatif(year: int, month: int, changes: dict, *,
                allow_extrapolation: bool = False) -> dict:
    """Return ensemble_v2 reference plus scenario-modified forecast, with honest model distinction.

    v4 determines the delta, then the delta is applied to ensemble_v2 target GWh.
    The raw v4 baseline and forecast baseline are BOTH disclosed.
    """
    from .whatif_engine.data_loader import load_data
    from .whatif_engine.scenario_simulator import simulate
    with _LOCK:
        fc = run_forecast(year, month)
        df,version,_ = load_data(INPUT)
        bundle = _v4_model_bundle(df, version)
        if not isinstance(changes, dict):
            raise ValueError('changes must be a JSON object')
        from .whatif_engine.config import RAW_TO_DRIVER
        unexpected = set(changes) - set(RAW_TO_DRIVER)
        if unexpected:
            raise ValueError(f'Unsupported scenario variables: {sorted(unexpected)}. Allowed: {list(RAW_TO_DRIVER)}')
        raw, contributions = simulate(bundle, df, year, month, changes,
                                      allow_extrapolation=allow_extrapolation)
        delta = float(raw['delta_gwh'])
        scenario_forecast = float(fc['target_forecast_gwh']) + delta
        run_id = _run_id('M1-WHATIF')
        if scenario_forecast < 0: raise ValueError('Scenario produces negative forecast demand')
        contribution_rows = contributions.to_dict(orient='records')
        result = {'run_id': run_id, 'forecast_run_id': fc['run_id'], 'status': 'SUCCEEDED',
                  'demo': False, 'target_month': fc['target_month'], 'model_version': 'ensemble_v2_plus_whatif_weather_delta',
                  'forecast_baseline_gwh': float(fc['target_forecast_gwh']),
                  'whatif_model_baseline_gwh': float(raw['baseline_gwh']),
                  'whatif_model_scenario_gwh': float(raw['scenario_gwh']),
                  'scenario_forecast_gwh': scenario_forecast, 'delta_gwh': delta,
                  'delta_pct_vs_forecast': delta / float(fc['target_forecast_gwh']) * 100 if fc['target_forecast_gwh'] else None,
                  'contributions': contribution_rows, 'warnings': raw['warnings'] + [
                      'Scenario forecast = ensemble_v2 forecast + weather-response delta; exploratory, not causal',
                      'ensemble_v2 and the response model use different baselines; the full response delta is anchored to ensemble_v2 for display, not a direct ensemble intervention'],
                  'applied_changes': raw['applied_changes'],
                  'points': [{**p, 'scenario_gwh': scenario_forecast if p['month'] == fc['target_month'] else None}
                             for p in fc['points']]}
        run_dir = RUNS / run_id
        _atomic_csv(run_dir / 'whatif_contributions.csv', contribution_rows or [{'factor':'no_changes','factor_group':'none','delta_gwh':0.0,'method':'none'}])
        _atomic_csv(run_dir / 'whatif_chart.csv', result['points'])
        _atomic_json(run_dir / 'whatif_result.json', {k:v for k,v in result.items() if k != 'points'})
        _atomic_csv(OUTPUT / 'whatif_chart.csv', result['points'])
        _atomic_json(OUTPUT / 'app_whatif_latest.json', {k:v for k,v in result.items() if k != 'points'})
        return result


def main():
    parser = argparse.ArgumentParser(description='M1 TEIP app pipeline')
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('history')
    f=sub.add_parser('forecast');f.add_argument('--year',type=int,required=True);f.add_argument('--month',type=int,required=True)
    s=sub.add_parser('whatif');s.add_argument('--year',type=int,required=True);s.add_argument('--month',type=int,required=True)
    s.add_argument('--scenario',type=Path,required=True)
    args=parser.parse_args()
    if args.command=='history': result=history()
    elif args.command=='forecast': result=run_forecast(args.year,args.month)
    else:
        payload=json.loads(args.scenario.read_text(encoding='utf-8'))
        if any(k in payload for k in ('assumed_elasticities', 'structural_changes_pct')):
            raise ValueError('Economic elasticity inputs are no longer accepted')
        result=run_whatif(args.year,args.month,payload.get('changes',{}),
                          allow_extrapolation=payload.get('allow_extrapolation',False))
    print(json.dumps(_jsonable({k:v for k,v in result.items() if k!='points'}),indent=2,allow_nan=False))


if __name__=='__main__':
    # For direct execution, project root import works with -m from TEIP root.
    main()
