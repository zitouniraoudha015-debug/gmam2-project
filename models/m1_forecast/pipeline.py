"""TEIP M1 application adapter: model.py CSV outputs + unmodified what_if.py simulator.

All inputs/outputs live under TEIP/data. Importable from FastAPI and standalone.
No synthetic numbers. No DB. No model fitting inside the frontend.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
import shutil
import hashlib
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
MODEL_VERSION = 'xgboost_m1_cli_adapter_v1'
XGB_PARAMS = dict(n_estimators=100, max_depth=3, learning_rate=0.05,
                  subsample=0.8, colsample_bytree=0.8, random_state=42)
EXCLUDE_COLS = {'month', 'demand_gwh', 'demand_gwh_per_day', 'demand_provisional'}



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


def _read_frame():
    df = pd.read_csv(INPUT)
    df['month'] = pd.to_datetime(df['month']).dt.to_period('M').dt.to_timestamp()
    df = df.sort_values('month').reset_index(drop=True)
    df['demand_gwh'] = pd.to_numeric(df['demand_gwh'], errors='raise')
    if df.empty or df['month'].isna().any() or df['month'].duplicated().any():
        raise ValueError('Expected one valid row per month')
    if len(df) < 24 or not np.isfinite(df['demand_gwh']).all() or (df['demand_gwh'] < 0).any():
        raise ValueError('Expected at least 24 months of finite nonnegative demand')
    if len(pd.period_range(df.month.iloc[0], df.month.iloc[-1], freq='M')) != len(df):
        raise ValueError('Missing months in master_monthly.csv')
    return df


def _series(df=None):
    df = _read_frame() if df is None else df
    return pd.Series(df.demand_gwh.to_numpy(dtype=float), index=pd.PeriodIndex(df.month, freq='M'))


def _dataset_hash():
    return hashlib.sha256(INPUT.read_bytes()).hexdigest()


def _bundle(df, dataset_hash):
    train = df[df.month < '2026-01']
    if train.empty:
        raise ValueError('No training data before January 2026')
    return {'features': [c for c in train if c not in EXCLUDE_COLS and pd.api.types.is_numeric_dtype(train[c])],
            'dataset_hash': dataset_hash}


# Run the actual supplied interactive module in a separate process. Its paths
# are overridden only inside that process; source files are never edited.
_CHILD = """
import importlib.util, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location('teip_whatif_cli', sys.argv[1])
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.INPUT = Path(sys.argv[2])
module.OUTPUT_DIR = Path(sys.argv[3])
module.run_recursive_simulation()
"""


def _engine(year, month, changes=None, *, publish_dir=None):
    target = f'{year:04d}-{month:02d}'
    edits = changes or {}
    lines = [target, 'oui' if edits else 'non']
    for factor, value in edits.items():
        lines.extend([factor, str(value)])
    if edits:
        lines.append('stop')
    module = Path(__file__).resolve().with_name('what_if.py')
    if not module.is_file():
        raise FileNotFoundError(f'Missing simulator: {module}')
    with tempfile.TemporaryDirectory(prefix='teip-m1-') as tmp:
        folder = Path(tmp)
        snapshot = folder / 'master_monthly.csv'
        shutil.copyfile(INPUT, snapshot)
        digest = hashlib.sha256(snapshot.read_bytes()).hexdigest()
        if digest != _dataset_hash():
            raise ValueError('Dataset changed while preparing simulator')
        artifacts = folder / 'outputs'
        try:
            proc = subprocess.run([sys.executable, '-c', _CHILD, str(module), str(snapshot), str(artifacts)],
                                  input='\n'.join(lines)+'\n', text=True, encoding='utf-8', errors='replace',
                                  capture_output=True, timeout=180, cwd=str(module.parent),
                                  env={**os.environ, 'PYTHONIOENCODING':'utf-8', 'MPLBACKEND':'Agg', 'OMP_NUM_THREADS':'2'})
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError('what_if.py exceeded the 180-second execution timeout') from exc
        if proc.returncode:
            raise RuntimeError('what_if.py failed: '+(proc.stderr or proc.stdout)[-3000:])
        result = json.loads((artifacts/'whatif_results.json').read_text(encoding='utf-8'))
        forecast = pd.read_csv(artifacts/'recursive_forecast.csv')
        base = pd.read_csv(artifacts/'baseline_features.csv').iloc[0].drop('month').to_dict()
        if result['month'] != target or forecast.month.iloc[-1] != target:
            raise RuntimeError('Simulator returned a different target month')
        if not np.isfinite(forecast.forecast_gwh).all() or not np.isfinite([result['baseline_gwh'],result['scenario_gwh']]).all():
            raise RuntimeError('Simulator produced nonfinite demand')
        if not np.isclose(forecast.forecast_gwh.iloc[-1],result['baseline_gwh']):
            raise RuntimeError('Simulator baseline outputs disagree')
        for c,v in edits.items():
            modified = pd.read_csv(artifacts/'scenario_features.csv').iloc[0]
            if c not in modified or not np.isclose(float(modified[c]),v):
                raise RuntimeError(f'Simulator did not apply {c}')
        if digest != _dataset_hash():
            raise ValueError('Dataset changed during simulation; retry')
        if publish_dir is not None:
            publish_dir.mkdir(parents=True, exist_ok=True)
            for file in artifacts.iterdir():
                if file.is_file(): shutil.copyfile(file,publish_dir/file.name)
        return forecast, base, result


def benchmark_outputs():
    """Read model.py outputs, never import its top-level training script."""
    result = {}
    for key, name in [('metrics','forecast_metrics.csv'),
                      ('feature_importance','feature_importance_model1.csv'),
                      ('holdout_predictions','forecast_monthly_tunisia.csv'),
                      ('oos_residuals','oos_residuals_tunisia.csv')]:
        path = OUTPUT / name
        result[key] = _jsonable(pd.read_csv(path).to_dict('records')) if path.is_file() else []
    result['provenance_note'] = 'Offline benchmark files; dataset fingerprint not recorded by current model.py. Holdout predictions are not future forecasts.'
    return result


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
    """Run the benchmark's XGBoost configuration without importing model.py."""
    with _LOCK:
        dataset_hash = _dataset_hash()
        df = _read_frame()
        if dataset_hash != _dataset_hash():
            raise ValueError('Dataset changed while reading; retry forecast')
        series = _series(df)
        horizon = _date_to_horizon(series, year, month)
        bundle = _bundle(df, dataset_hash)
        run_id = _run_id('M1-FC')
        forecast, base, raw = _engine(year, month, publish_dir=RUNS/run_id/'engine' if publish else None)
        forecast['horizon'] = np.arange(1,len(forecast)+1)
        for c in ('lower_80','upper_80','lower_95','upper_95'): forecast[c] = None
        future_rows = []
        for r in forecast.to_dict(orient='records'):
            future_rows.append({'month': str(r['month']), 'demand_gwh': None,
                                'forecast_gwh': float(r['forecast_gwh']),
                                'lower_80': _jsonable(r['lower_80']), 'upper_80': _jsonable(r['upper_80']),
                                'lower_95': _jsonable(r['lower_95']), 'upper_95': _jsonable(r['upper_95']),
                                'is_forecast': True})
        model_rows = [{**r, 'run_id': run_id, 'dataset_version': bundle['dataset_hash'],
                       'model_version': MODEL_VERSION, 'status': 'SUCCEEDED'}
                      for r in forecast.to_dict(orient='records')]
        points = _history_rows(series) + future_rows
        result = {'run_id': run_id, 'status': 'SUCCEEDED', 'model_version': MODEL_VERSION,
                  'demo': False, 'target_month': f'{year:04d}-{month:02d}',
                  'last_observed_month': str(series.index[-1]), 'horizon': horizon,
                  'target_forecast_gwh': future_rows[-1]['forecast_gwh'],
                  'points': points, 'interval_note': 'No calibrated recursive prediction intervals available',
                  'baseline_features': _jsonable(base), 'benchmark': benchmark_outputs(),
                  'model_spec': {'algorithm': 'XGBoost', 'features': bundle['features'], 'future_driver_source': '2025 same-month reference plus approximate calendar and recursive demand lags', 'training_run_id': raw['run_id'], 'parameters': XGB_PARAMS, 'dataset_hash': dataset_hash, 'training_scope': 'before 2026-01-01', 'warning': 'Full benchmark features retained; future driver assumptions and possible target proxies mean holdout accuracy does not validate future accuracy'}}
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
    if result.get('model_version') != MODEL_VERSION or result.get('model_spec', {}).get('dataset_hash') != _dataset_hash():
        return {**history(), 'run_id': None, 'status': 'HISTORY_ONLY', 'target_month': None, 'horizon': 0}
    rows = pd.read_csv(chart).replace({np.nan: None}).to_dict(orient='records')
    result['points'] = rows
    result['demo'] = False
    return result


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
    df = _read_frame()
    bundle = _bundle(df, _dataset_hash())
    entries = []
    for factor, (label, description, unit, integer) in FACTOR_DETAILS.items():
        if factor not in bundle['features']:
            continue
        x = df[factor].dropna()
        entries.append(dict(factor=factor, group={'temp_mean':'temperature','cdd_18':'cooling','hdd_18':'heating','heatwave_days':'heatwaves','precipitation_mm':'rainfall'}[factor], unit=unit, label=label, description=description, display_unit=unit, integer=integer, editable=True, observed_min=float(x.min()), observed_max=float(x.max()), status='ASSOCIATIONAL_MODEL_RESPONSE', evidence_type='learned_from_monthly_data', scenario_role='conditional_association'))
    return {'demo':False,'model_version':MODEL_VERSION,'dataset_version':bundle['dataset_hash'],'factors':entries,'limitations':'Conditional XGBoost responses; not causal. Five app weather controls retained.'}


def factor_baseline(year: int, month: int) -> dict:
    with _LOCK:
        df = _read_frame()
        bundle = _bundle(df, _dataset_hash())
        target = pd.Timestamp(year=year, month=month, day=1)
        if target > df.month.iloc[-1]:
            _date_to_horizon(_series(df), year, month)
        _, base, raw = _engine(year, month)
        pred = raw['baseline_gwh']
        values = {f:float(base[f]) for f in FACTOR_DETAILS if f in base}
        observed = df[df.month.dt.month == month]
        distribution = {}
        for f,v in values.items():
            x = observed[f].dropna()
            distribution[f] = dict(min=float(x.min()),max=float(x.max()),mean=float(x.mean()),median=float(x.median()),count=len(x),default_edit_value=int(round(v)) if f=='heatwave_days' else v)
        historical = target <= df.month.iloc[-1]
        refs = df[(df.month.dt.year==2025)&(df.month.dt.month==month)]
        source = 'HISTORICAL_OBSERVED_WEATHER' if historical else ('FUTURE_2025_REFERENCE' if not refs.empty else 'FUTURE_PREVIOUS_ROW_REFERENCE')
        return _jsonable(dict(year=year,month=month,source=source,source_label='Recorded weather' if historical else '2025 reference or previous row fallback; not a weather forecast',values=values,month_support=distribution,reference_months=observed.month.dt.strftime('%Y-%m').tolist(),n_reference_months=len(observed),dataset_version=bundle['dataset_hash'],demo=False,baseline_gwh=pred))


def run_whatif(year: int, month: int, changes: dict, *, allow_extrapolation: bool=False) -> dict:
    with _LOCK:
        if not isinstance(changes,dict): raise ValueError('changes must be a JSON object')
        fc = run_forecast(year, month)
        df = _read_frame()
        bundle = _bundle(df, _dataset_hash())
        if bundle['dataset_hash'] != fc['model_spec']['dataset_hash']:
            raise ValueError('Dataset changed during forecast; retry')
        base = fc['baseline_features']
        baseline = fc['target_forecast_gwh']
        warnings = ['Conditional XGBoost response, not causal. Future drivers copied from 2025 or previous row; calendar is approximate and Ramadan estimates cover 2026–2027 only.', 'Benchmark may include same-month target proxies. Future forecast accuracy is not established.']
        applied = {}
        edits = {}
        groups = {'temp_mean':'temperature','cdd_18':'cooling','hdd_18':'heating','heatwave_days':'heatwaves','precipitation_mm':'rainfall'}
        for f,v in changes.items():
            if f not in FACTOR_DETAILS or f not in bundle['features']: raise ValueError(f'Unsupported app scenario factor: {f}')
            v=float(v)
            if not np.isfinite(v): raise ValueError(f'{f} must be finite')
            if f!='temp_mean' and v<0: raise ValueError(f'{f} must be nonnegative')
            if f=='heatwave_days' and (not v.is_integer() or v>pd.Period(year=year,month=month,freq='M').days_in_month): raise ValueError('Invalid heatwave days')
            lo,hi=df[f].min(),df[f].max()
            if not lo<=v<=hi:
                if not allow_extrapolation: raise ValueError(f'{f} outside historical range [{lo},{hi}]')
                warnings.append(f'{f} outside global historical range')
            same=df.loc[df.month.dt.month==month,f]
            if not same.min()<=v<=same.max(): warnings.append(f'{f} outside same-month historical range')
            edits[f]=v
            applied[f]=dict(baseline=_jsonable(base[f]),scenario=v,mode='LEARNED_MODEL_RESPONSE')
        if set(edits)&{'temp_mean','cdd_18','hdd_18','heatwave_days'}:
            warnings.append('Related weather features are held constant; check physical consistency of the scenario.')
        run_id = _run_id('M1-WHATIF')
        forecast, scenario_base, raw = _engine(year, month, edits, publish_dir=RUNS/run_id/'engine')
        if not np.isclose(raw['baseline_gwh'],baseline):
            raise RuntimeError('Forecast and scenario baselines disagree')
        scenario = float(raw['scenario_gwh'])
        delta = scenario-baseline
        modified = {**scenario_base, **edits}
        contributions = []
        if len(edits)==1:
            f=next(iter(edits))
            contributions.append(dict(factor=f,factor_group=groups[f],delta_gwh=delta,method='single_factor_difference'))
        elif len(edits)>1:
            warnings.append('The standalone simulator returns a joint scenario effect, not individual Shapley contributions.')
        result=dict(run_id=run_id,forecast_run_id=fc['run_id'],status='SUCCEEDED',demo=False,target_month=fc['target_month'],model_version=MODEL_VERSION,forecast_baseline_gwh=baseline,whatif_model_baseline_gwh=baseline,whatif_model_scenario_gwh=scenario,scenario_forecast_gwh=scenario,delta_gwh=delta,delta_pct_vs_forecast=100*delta/baseline if baseline else None,contributions=contributions,warnings=warnings,applied_changes=applied,points=[{**p,'scenario_gwh':scenario if p['month']==fc['target_month'] else None} for p in fc['points']])
        run_dir=RUNS/run_id
        _atomic_csv(run_dir/'whatif_contributions.csv',contributions or [dict(factor='joint_effect' if edits else 'no_changes',factor_group='none',delta_gwh=delta,method='joint_only' if edits else 'none')])
        _atomic_csv(run_dir/'whatif_chart.csv',result['points'])
        _atomic_json(run_dir/'whatif_result.json',{k:v for k,v in result.items() if k!='points'})
        _atomic_csv(OUTPUT/'whatif_chart.csv',result['points'])
        _atomic_json(OUTPUT/'app_whatif_latest.json',{k:v for k,v in result.items() if k!='points'})
        # Publish exact shared-engine inputs and outputs separately from CLI files.
        folder=OUTPUT/'what_if'/'app'
        _atomic_csv(folder/'recursive_forecast.csv',forecast.to_dict('records'))
        _atomic_csv(folder/'baseline_features.csv',[{'month':fc['target_month'],**base}])
        _atomic_csv(folder/'scenario_features.csv',[{'month':fc['target_month'],**modified}])
        summary=dict(run_id=run_id,month=fc['target_month'],model='XGBoost',baseline_gwh=baseline,scenario_gwh=scenario,delta_gwh=delta,delta_pct=result['delta_pct_vs_forecast'],changes=edits)
        _atomic_json(folder/'whatif_results.json',summary)
        _atomic_csv(folder/'whatif_results.csv',[{**summary,'changes':json.dumps(edits)}])
        return result


def main():
    parser = argparse.ArgumentParser(description='M1 TEIP app pipeline')
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('history')
    sub.add_parser('benchmark')
    sub.add_parser('latest')
    sub.add_parser('factors')
    b=sub.add_parser('baseline');b.add_argument('--year',type=int,required=True);b.add_argument('--month',type=int,required=True)
    f=sub.add_parser('forecast');f.add_argument('--year',type=int,required=True);f.add_argument('--month',type=int,required=True)
    s=sub.add_parser('whatif');s.add_argument('--year',type=int,required=True);s.add_argument('--month',type=int,required=True)
    s.add_argument('--scenario',type=Path,required=True)
    args=parser.parse_args()
    if args.command=='history': result=history()
    elif args.command=='benchmark': result=benchmark_outputs()
    elif args.command=='latest': result=latest_forecast()
    elif args.command=='factors': result=factors()
    elif args.command=='baseline': result=factor_baseline(args.year,args.month)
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
