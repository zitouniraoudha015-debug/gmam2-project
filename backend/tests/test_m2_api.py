import shutil

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from models.m2_anomalies import pipeline

client = TestClient(app)


def test_status_reports_real_outputs():
    r = client.get('/api/v1/m2/status')
    assert r.status_code == 200
    body = r.json()
    assert body['demo'] is False and body['available'] is True and body['missing'] == []
    assert body['fusion']['inputs_changed_since_fusion'] is False
    assert body['detectors']['isolation_forest']['status'] == 'PARTIAL'


def test_overview_counts_match_saved_fusion_run():
    body = client.get('/api/v1/m2/overview').json()
    cons, prod = body['series']['consumption'], body['series']['production']
    assert cons['status_counts']['anomalie_confirmee'] == 1
    assert prod['status_counts']['anomalie_confirmee'] == 13
    assert cons['n_months'] == 258 and prod['n_months'] == 225
    assert body['to_diagnose']['n_rows'] == 79
    assert body['caveats']


def test_series_has_observed_values_and_all_statuses_valid():
    for name, n in (('consumption', 258), ('production', 225)):
        body = client.get(f'/api/v1/m2/series/{name}').json()
        assert body['total'] == n and body['demo'] is False
        assert {row['final_status'] for row in body['items']} <= set(pipeline.STATUSES)
        assert any(row['actual_gwh'] is not None for row in body['items'])


def test_unknown_series_is_rejected():
    assert client.get('/api/v1/m2/series/gas').status_code == 400


def test_diagnostics_filters_and_priority_order():
    body = client.get('/api/v1/m2/diagnostics').json()
    assert body['total'] == 79
    prios = [row['priority_level'] for row in body['items']]
    assert prios == sorted(prios)
    confirmed = client.get('/api/v1/m2/diagnostics', params={'final_status': 'anomalie_confirmee'}).json()
    assert confirmed['total'] == 14
    assert client.get('/api/v1/m2/diagnostics', params={'priority': 9}).status_code == 422
    assert client.get('/api/v1/m2/diagnostics', params={'final_status': 'x'}).status_code == 400


def test_performance_and_validation_tables():
    perf = client.get('/api/v1/m2/performance').json()
    assert perf['isolation_forest'] and perf['stl'] and 'not comparable' in perf['note']
    names = client.get('/api/v1/m2/validation').json()['tables']
    assert 'sensibilite_seuils' in names
    assert client.get('/api/v1/m2/validation/sensibilite_seuils').json()['total'] > 0
    assert client.get('/api/v1/m2/validation/../../etc/passwd').status_code == 404
    assert client.get('/api/v1/m2/validation/nope').status_code == 404


def test_refresh_reproduces_saved_results(tmp_path, monkeypatch):
    """Refresh into a scratch copy of the outputs; the committed files stay untouched."""
    scratch = tmp_path / 'm2'
    shutil.copytree(pipeline.OUT, scratch)
    monkeypatch.setattr(pipeline, 'OUT', scratch)
    monkeypatch.setattr(pipeline, 'DETECTORS', scratch / 'detectors')
    monkeypatch.setattr(pipeline, 'FUSION', scratch / 'fusion')
    monkeypatch.setattr(pipeline, 'VALIDATION', scratch / 'fusion' / 'validation')
    r = client.post('/api/v1/m2/refresh')
    assert r.status_code == 200 and r.json()['accepted'] is True
    assert r.json()['to_diagnose']['n_rows'] == 79
    assert client.get('/api/v1/m2/status').json()['fusion']['inputs_changed_since_fusion'] is False


def test_refresh_fails_loudly_when_detector_output_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, 'DETECTORS', tmp_path / 'empty')
    r = client.post('/api/v1/m2/refresh')
    assert r.status_code == 400 and 'missing' in r.json()['detail'].lower()
