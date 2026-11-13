"""TEIP main dashboard: real CSV -> annual panel -> six KPIs -> UI API.

Default inputs:
  data/main_dashboard/raw/{electricity_mix,energy_tunisia,macro_tunisia,countries_energy,countries_reference}.csv
  data/main_dashboard/external/steg_peak_demand.csv
Outputs: data/models_output/main_dashboard/*.csv and *.json

Use: py -m models.main_dashboard.pipeline run [--force]
     py -m models.main_dashboard.pipeline status
No database or synthetic fallback is used.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
if __package__ in (None, ""):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from models.main_dashboard import build_panel, compute_kpis
else:
    from . import build_panel, compute_kpis

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'data' / 'main_dashboard' / 'raw'
EXT = ROOT / 'data' / 'main_dashboard' / 'external'
OUTPUT = ROOT / 'data' / 'models_output' / 'main_dashboard'
REQUIRED = [RAW / name for name in ('electricity_mix.csv', 'energy_tunisia.csv', 'macro_tunisia.csv', 'countries_energy.csv', 'countries_reference.csv')] + [EXT / 'steg_peak_demand.csv']
ARTIFACTS = ('tunisia_energy_panel.csv', 'peers_carbon_intensity.csv', 'kpis_annual.csv', 'kpi_summary.json')
LOCK = threading.RLock()


def stamp() -> str:
    h = hashlib.sha256()
    for path in REQUIRED:
        if not path.is_file():
            continue
        h.update(str(path.relative_to(ROOT)).encode())
        with path.open('rb') as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b''):
                h.update(chunk)
    return h.hexdigest()[:16]


def missing_inputs() -> list[str]:
    return [str(x) for x in REQUIRED if not x.is_file()]


def _manifest() -> dict:
    path = OUTPUT / 'run_manifest.json'
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError):
        return {}


def status() -> dict:
    manifest = _manifest()
    missing = missing_inputs()
    complete = all((OUTPUT / name).is_file() for name in ARTIFACTS)
    signature = stamp() if not missing else None
    return {
        'ready': complete,
        'status': 'SUCCEEDED' if complete else ('MISSING_INPUTS' if missing else 'NOT_INITIALIZED'),
        'missing_inputs': missing,
        'inputs_changed': bool(signature and complete and signature != manifest.get('dataset_version')),
        'dataset_version': manifest.get('dataset_version'),
        'current_input_version': signature,
        'run_id': manifest.get('run_id'),
        'updated_utc': manifest.get('updated_utc'),
        'years': manifest.get('years', []),
        'output_dir': str(OUTPUT),
        'message': manifest.get('message'),
    }


def _safe_num(x):
    if pd.isna(x):return None
    return float(x) if isinstance(x, (np.floating, float)) else int(x) if isinstance(x, (np.integer, int)) else x


def _serializable(obj):
    if isinstance(obj, dict):return {k: _serializable(v) for k,v in obj.items()}
    if isinstance(obj, list):return [_serializable(v) for v in obj]
    return _safe_num(obj)


def run(force: bool = False) -> dict:
    """Compute once if outputs are missing; run with force=True on manual refresh.
    Existing validated outputs remain on disk if a new run fails.
    """
    with LOCK:
        st = status()
        if st['ready'] and not force:
            return st
        if st['missing_inputs']:
            raise FileNotFoundError('Main dashboard input CSVs missing: ' + ', '.join(st['missing_inputs']))
        OUTPUT.mkdir(parents=True, exist_ok=True)
        version = stamp()
        panel = build_panel.build()
        peers = build_panel.build_peers()
        if panel.empty or peers.empty:
            raise ValueError('No dashboard records available from input files')
        if panel.isna().any().any():
            where = panel.columns[panel.isna().any()].tolist()
            raise ValueError(f'Missing panel values in {where}: check raw/external inputs before publishing KPIs')
        if (panel[['demand_gwh','generation_gwh','cap_gas_mw','steg_peak_mw','gdp_bn_usd_2015']] <= 0).any().any():
            raise ValueError('One or more non-positive denominator or demand/capacity values in annual panel')
        metrics = compute_kpis.compute(panel)
        if not np.isfinite(metrics.to_numpy(dtype=float)).all():
            raise ValueError('Non-finite KPI generated; check raw units and denominators')
        payload = compute_kpis.summarise(metrics, compute_kpis.extras(panel, peers))
        payload = _serializable(payload)
        if len(payload['kpis']) != 6 or any(len(k['values']) != len(payload['years']) for k in payload['kpis']):
            raise ValueError('Unexpected KPI shape')
        run_id = 'MAIN-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:6]
        manifest = {'run_id': run_id, 'status': 'SUCCEEDED', 'dataset_version': version,
                    'model_version': 'teammate-six-kpi-v1-teip-integration', 'updated_utc': datetime.now(timezone.utc).isoformat(),
                    'years': [int(panel.index.min()), int(panel.index.max())], 'inputs': [str(x) for x in REQUIRED],
                    'output_dir': str(OUTPUT), 'message': 'Computed from local main_dashboard raw/external CSV inputs; no synthetic data.'}
        # Write all outputs via temporary sibling files and promote once validated.
        prepared = {
            'tunisia_energy_panel.csv': panel.to_csv(index=True),
            'peers_carbon_intensity.csv': peers.to_csv(index=False),
            'kpis_annual.csv': metrics.to_csv(index=True),
            'kpi_summary.json': json.dumps(payload, indent=2, allow_nan=False),
            'run_manifest.json': json.dumps(manifest, indent=2),
        }
        temp_paths = []
        try:
            for name, data in prepared.items():
                temp = OUTPUT / (name + '.' + uuid.uuid4().hex[:8] + '.tmp')
                temp.write_text(data, encoding='utf-8')
                temp_paths.append((temp, OUTPUT / name))
            for temp, final in temp_paths:
                os.replace(temp, final)
        finally:
            for temp, _ in temp_paths:
                temp.unlink(missing_ok=True)
        return status()


def ensure_initialized() -> dict:
    # Initial run only when no valid products exist; changed inputs require explicit Refresh.
    return run(force=False)


def dataset() -> dict:
    st = ensure_initialized()
    summary = json.loads((OUTPUT / 'kpi_summary.json').read_text(encoding='utf-8'))
    return {'demo': False, 'years': summary['years'], 'kpis': summary['kpis'], 'extras': summary['extras'], 'provenance': st}


def panel_rows(start: int | None = None, end: int | None = None) -> list[dict]:
    ensure_initialized()
    frame = pd.read_csv(OUTPUT / 'tunisia_energy_panel.csv')
    if start is not None: frame = frame[frame['year'] >= start]
    if end is not None: frame = frame[frame['year'] <= end]
    return _serializable(frame.replace({np.nan: None}).to_dict(orient='records'))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['run', 'status'])
    parser.add_argument('--force', action='store_true')
    args = parser.parse_args()
    print(json.dumps(status() if args.action=='status' else run(force=args.force), indent=2))

if __name__ == '__main__':
    main()
