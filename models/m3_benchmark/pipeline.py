"""M3 CSV-only orchestrator for TEIP's interactive benchmark workspace.

A single automatic bootstrap runs the entire M3 chain when outputs are missing.
Later dataset edits DO NOT silently run models: POST /refresh is the only UI
recompute action. Data/plots are read from model-produced CSVs, never synthesized.

CLI: py -m models.m3.pipeline status | refresh | overview
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(os.getenv('TEIP_ROOT') or Path(__file__).resolve().parents[2]).resolve()
HERE = Path(__file__).resolve().parent
INPUT = ROOT / 'data' / 'models_input' / 'm3'
OUTPUT = ROOT / 'data' / 'models_output' / 'm3'
SECTIONS = {
    'country_profiler': OUTPUT / 'country_profiler',
    'country_similarity': OUTPUT / 'country_similarity',
    'dynamic_benchmark': OUTPUT / 'dynamic_benchmark',
}
# Paths are *explicit allowlisted* output files. Do not expose arbitrary disk reads.
SOURCES = {
    'profiles': ('country_profiler', 'country_profiles.csv'),
    'indicators': ('country_profiler', 'country_benchmark.csv'),
    'data_quality': ('country_profiler', 'countries_reference.csv'),
    'ranking': ('country_similarity', 'similarity_ranking.csv'),
    'clusters': ('country_similarity', 'country_clusters.csv'),
    'group_profiles': ('country_similarity', 'group_profiles.csv'),
    'pca_scores': ('country_similarity', 'pca_scores.csv'),
    'pca_loadings': ('country_similarity', 'pca_loadings.csv'),
    'stability': ('country_similarity', 'stability_tests.csv'),
    'shocks': ('dynamic_benchmark', 'shocks_global_vs_national.csv'),
    'shocks_stability': ('dynamic_benchmark', 'shocks_stability.csv'),
    'elasticity': ('dynamic_benchmark', 'elasticity_demand_gdp.csv'),
    'elasticity_summary': ('dynamic_benchmark', 'elasticity_summary.csv'),
    'seasonality': ('dynamic_benchmark', 'seasonality_profiles.csv'),
    'seasonality_summary': ('dynamic_benchmark', 'seasonality_summary.csv'),
    'forecast_errors': ('dynamic_benchmark', 'benchmark_forecast_errors.csv'),
}
# Optional documentary references are separate from Sarra's country directory.
OPTIONAL_SOURCES = {
    # Our curated copy (with *_en columns) comes first so a regenerated file elsewhere never overrides it.
    'references': [OUTPUT / 'country_references' / 'country_references.csv', OUTPUT / 'country_references.csv', OUTPUT / 'country_profiler' / 'country_references.csv'],
    'reference_evidence': [OUTPUT / 'country_references' / 'country_references_evidence.csv', OUTPUT / 'country_references_evidence.csv', OUTPUT / 'country_profiler' / 'country_references_evidence.csv'],
}
CORE = ('profiles', 'indicators', 'ranking', 'clusters', 'pca_loadings', 'shocks', 'elasticity', 'seasonality', 'forecast_errors')
RUNS = OUTPUT / 'app_runs'
LOCK = OUTPUT / '.m3_model_run.lock'
MUTEX = threading.Lock()


def utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def source_path(name: str) -> Path:
    if name in SOURCES:
        section, filename = SOURCES[name]
        return SECTIONS[section] / filename
    if name in OPTIONAL_SOURCES:
        return next((p for p in OPTIONAL_SOURCES[name] if p.is_file()), OPTIONAL_SOURCES[name][0])
    raise ValueError(f'Unknown M3 dataset: {name}')


def input_fingerprint() -> str | None:
    """Fingerprint all present CSV inputs without mutating any source."""
    files = sorted(INPUT.glob('*.csv')) if INPUT.exists() else []
    if not files:
        return None
    digest = hashlib.sha256()
    for path in files:
        digest.update(path.name.encode())
        with path.open('rb') as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b''):
                digest.update(block)
    return digest.hexdigest()[:16]


def inputs_ready() -> bool:
    return all((INPUT / n).is_file() for n in ('countries_energy.csv', 'countries_reference.csv'))


def rows_from_csv(path: Path, max_lines: int = 15000) -> tuple[list[dict[str, Any]], list[str], bool]:
    if not path.is_file():
        return [], [], False
    if path.stat().st_size > 45_000_000:
        raise ValueError('Dataset is too large for the interactive M3 endpoint')
    with path.open(encoding='utf-8-sig', newline='') as handle:
        reader = csv.DictReader(handle)
        columns = list(reader.fieldnames or [])
        records = []
        for i, row in enumerate(reader):
            if i >= max_lines:
                return records, columns, True
            records.append({k: None if v in ('', None) else v for k, v in row.items()})
        return records, columns, False


def dataset(name: str, *, limit: int = 10000, country: str | None = None,
            measure: str | None = None, indicator: str | None = None,
            scope: str | None = None, group: str | None = None) -> dict:
    if limit < 1 or limit > 15000:
        raise ValueError('limit must be in [1, 15000]')
    path = source_path(name)
    items, cols, truncated = rows_from_csv(path)
    filters = {'country': country, 'measure': measure, 'indicator': indicator, 'scope': scope, 'group': group}
    aliases = {'country': ('country', 'pays'), 'scope': ('scope', 'perimetre')}
    for key, value in filters.items():
        if value:
            fields = aliases.get(key, (key,))
            items = [r for r in items if any(str(r.get(field) or '').lower() == value.lower() for field in fields)]
    total = len(items)
    displayed = items[:limit]
    metadata = {}
    if displayed:
        first = displayed[0]
        for key in ('run_id', 'dataset_version', 'model_version', 'status', 'run_status'):
            if first.get(key) is not None:
                metadata[key] = first[key]
    return {
        'name': name, 'available': path.is_file(), 'items': displayed,
        'columns': cols, 'total': total, 'truncated': truncated or total > limit,
        'source': str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
        'metadata': metadata, 'demo': False,
        # when the results file was last written (the page shows it when the run id carries no date)
        'modified_utc': datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat() if path.is_file() else None,
    }


def latest_run() -> dict | None:
    if not RUNS.exists():
        return None
    for path in sorted(RUNS.glob('*/run_manifest.json'), reverse=True):
        try:
            return json.loads(path.read_text(encoding='utf-8'))
        except (ValueError, OSError):
            continue
    return None


def reference_values() -> dict:
    """Start/end values of each reference's headline indicator (the first entry of its `indicators`
    column), read from the structured input series. Nothing is parsed from the French/English texts.
    Tunisia's values for the same indicator and period are returned once, for the lever header."""
    refs, _, _ = rows_from_csv(source_path('references'))
    series = INPUT / 'countries_energy.csv'
    plan, wanted = [], {}
    for r in refs:
        indicator = (r.get('indicators') or '').split(';')[0].strip() or None
        try:
            start, end = (int(x) for x in str(r.get('period') or '').split('-'))
        except ValueError:
            start = end = None
        plan.append((r, indicator, start, end))
        if indicator and start is not None:
            for country in (r.get('country'), 'TUN'):
                for year in (start, end):
                    wanted[(country, indicator, year)] = None
    units: dict[str, str | None] = {}
    if series.is_file():
        with series.open(encoding='utf-8-sig', newline='') as handle:
            for row in csv.DictReader(handle):
                try:
                    key = (row['country'], row['indicator'], int(row['year']))
                except (KeyError, ValueError):
                    continue
                if key in wanted:
                    try:
                        wanted[key] = float(row['value'])
                    except (TypeError, ValueError):
                        pass
                    units[key[1]] = row.get('unit') or None

    def point(country, indicator, start, end):
        return {'indicator': indicator, 'unit': units.get(indicator) if indicator else None,
                'start_year': start, 'end_year': end,
                'start_value': wanted.get((country, indicator, start)) if indicator else None,
                'end_value': wanted.get((country, indicator, end)) if indicator else None}

    items, tunisia = [], {}
    for r, indicator, start, end in plan:
        items.append({'reference_id': r.get('reference_id'), 'country': r.get('country'),
                      **point(r.get('country'), indicator, start, end)})
        if indicator and start is not None:
            tunisia[(indicator, start, end)] = point('TUN', indicator, start, end)
    return {'name': 'reference_values', 'available': bool(refs) and series.is_file(),
            'source': str(series), 'items': items, 'tunisia': list(tunisia.values())}


def status(*, start_bootstrap: bool = False) -> dict:
    if start_bootstrap:
        ensure_initialized()
    by_section = {}
    for section in SECTIONS:
        availability = {name: source_path(name).is_file()
                        for name, (owner, _) in SOURCES.items() if owner == section}
        by_section[section] = {'ready': all(availability.get(n, False) for n in CORE if n in availability),
                               'datasets': availability}
    previous = latest_run()
    fingerprint = input_fingerprint()
    return {
        'model': 'M3', 'demo': False,
        'sections': by_section,
        'input_available': inputs_ready(),
        'input_fingerprint': fingerprint,
        'input_changed_since_run': bool(previous and previous.get('input_fingerprint') and
                                         fingerprint != previous.get('input_fingerprint')),
        'latest_run': previous,
        'bootstrap_ready': all(source_path(name).is_file() for name in CORE),
        'reference_data_available': source_path('references').is_file(),
        'message': 'Real CSV results only. One initial run; refresh explicitly when inputs change.',
    }


def overview(*, start_bootstrap: bool = False) -> dict:
    info = status(start_bootstrap=start_bootstrap)
    clusters = dataset('clusters')['items']
    indicators = dataset('indicators')['items']
    return {**info, 'summary': {
        'countries': len({r['country'] for r in clusters if r.get('country')}),
        'indicators': len({r['indicator'] for r in indicators if r.get('indicator')}),
        'window': next((r.get('window') for r in clusters if r.get('window')), None),
        'groups': sorted({r['group'] for r in clusters if r.get('group')}),
    }}


def _save_manifest(path: Path, item: dict) -> None:
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(item, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(path)


def _execute(script: str, run_dir: Path, step: str = 'all', timeout: int = 1800) -> dict:
    path = HERE / script
    if not path.is_file():
        raise FileNotFoundError(f'M3 script missing: {path}')
    args = [sys.executable, str(path), '--input', str(INPUT), '--output', str(OUTPUT)]
    if script == 'dynamic_benchmark.py':
        args += ['--step', step]
    log = run_dir / f'{path.stem}.log'
    # Group scripts print accented text; with stdout redirected to a file Python would otherwise use the
    # Windows locale encoding (cp1252/cp1256) and crash with UnicodeEncodeError.
    env = {**os.environ, 'PYTHONUTF8': '1', 'PYTHONIOENCODING': 'utf-8'}
    with log.open('w', encoding='utf-8') as handle:
        completed = subprocess.run(args, cwd=str(HERE), stdout=handle, env=env,
                                   stderr=subprocess.STDOUT, timeout=timeout, check=False)
    if completed.returncode:
        tail = log.read_text(encoding='utf-8', errors='replace')[-2500:]
        raise RuntimeError(f'{script} failed (exit {completed.returncode}).\n{tail}')
    return {'script': script, 'log': str(log.relative_to(ROOT)), 'status': 'SUCCEEDED'}


def _publish_dynamic_outputs() -> None:
    """The dynamic_benchmark scripts write to dynamic_benchmark/rawen/; the page reads dynamic_benchmark/."""
    source = SECTIONS['dynamic_benchmark'] / 'rawen'
    for csv_file in source.glob('*.csv'):
        shutil.copy2(csv_file, SECTIONS['dynamic_benchmark'] / csv_file.name)


def _claim_lock() -> bool:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, f'{os.getpid()}|{utc()}'.encode())
        os.close(fd)
        return True
    except FileExistsError:
        # Prefer explicitly clearing a stuck lock rather than risking concurrent model runs.
        return False


def _run_worker(manifest_path: Path) -> None:
    run_dir = manifest_path.parent
    item = json.loads(manifest_path.read_text(encoding='utf-8'))
    owns_lock = False
    try:
        owns_lock = _claim_lock()
        if not owns_lock:
            raise RuntimeError('Another M3 execution holds the run lock. Check models_output/m3/.m3_model_run.lock')
        for script in ('country_profiler.py', 'country_similarity.py', 'dynamic_benchmark.py'):
            item['current_step'] = script
            _save_manifest(manifest_path, item)
            item['scripts'].append(_execute(script, run_dir))
            if script == 'dynamic_benchmark.py':
                _publish_dynamic_outputs()
            _save_manifest(manifest_path, item)
        item['status'] = 'SUCCEEDED' if all(source_path(key).is_file() for key in CORE) else 'PARTIAL'
        if item['status'] == 'PARTIAL':
            item['warning'] = 'Execution completed but one or more core output files are missing.'
    except Exception as exc:
        item['status'] = 'FAILED'
        item['error'] = str(exc)
    finally:
        item['current_step'] = None
        item['finished_utc'] = utc()
        _save_manifest(manifest_path, item)
        if owns_lock:
            try:
                LOCK.unlink(missing_ok=True)
            except OSError:
                pass


def request_refresh(*, reason: str = 'manual') -> dict:
    if reason not in ('manual', 'bootstrap'):
        raise ValueError('Invalid run reason')
    if not inputs_ready():
        raise FileNotFoundError('Missing countries_energy.csv and/or countries_reference.csv in data/models_input/m3')
    with MUTEX:
        last = latest_run()
        if last and last.get('status') in ('QUEUED', 'RUNNING'):
            return {'accepted': False, 'run': last, 'reason': 'already_running'}
        if LOCK.exists():
            return {'accepted': False, 'run': last, 'reason': 'locked'}
        run_id = 'M3-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-' + uuid.uuid4().hex[:6]
        run_dir = RUNS / run_id
        run_dir.mkdir(parents=True, exist_ok=False)
        manifest = {
            'run_id': run_id, 'status': 'RUNNING', 'reason': reason,
            'created_utc': utc(), 'finished_utc': None, 'current_step': 'queued',
            'input_fingerprint': input_fingerprint(), 'dataset_version': input_fingerprint(),
            'model_version': 'M3 pipeline orchestration 2.0', 'scripts': [],
        }
        manifest_path = run_dir / 'run_manifest.json'
        _save_manifest(manifest_path, manifest)
        thread = threading.Thread(target=_run_worker, args=(manifest_path,), daemon=True,
                                  name=f'm3-{run_id}')
        thread.start()
        return {'accepted': True, 'run': manifest}


def ensure_initialized() -> None:
    """Automatically run ONCE only when core outputs do not exist and no run has been attempted.
    If inputs later change, only the UI Refresh action can request another run.
    """
    if not inputs_ready() or all(source_path(name).is_file() for name in CORE):
        return
    if latest_run() is not None or LOCK.exists():
        return
    request_refresh(reason='bootstrap')


def main() -> None:
    parser = argparse.ArgumentParser(description='TEIP M3 integrated interactive pipeline')
    parser.add_argument('command', choices=['status', 'overview', 'refresh'])
    a = parser.parse_args()
    result = status() if a.command == 'status' else (overview() if a.command == 'overview' else request_refresh())
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if a.command == 'refresh' and result['accepted']:
        # CLI needs to keep the worker alive; API requests run it within the server lifetime.
        import time
        while latest_run() and latest_run()['status'] == 'RUNNING':
            time.sleep(2)
        final = latest_run()
        print(json.dumps(final, ensure_ascii=False, indent=2))
        if final and final['status'] not in ('SUCCEEDED', 'PARTIAL'):
            raise SystemExit(1)


if __name__ == '__main__':
    main()
