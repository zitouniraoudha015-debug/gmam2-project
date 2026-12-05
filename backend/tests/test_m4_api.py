"""M4 integration tests: API contract, storage, agent workflow, and real-M1 input handling.

Most tests use the all-MOCK manifest (sources.mock.yml) so the optimization is feasible, fast and independent of
the real data; the last tests check that the real-M1 manifest reads the real M1 output and reports problems
honestly. The default manifest (sources.yml) is the real-data one and is tested in test_m4_calibration.py.
"""
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from models.m4_optimization import store
from models.m4_optimization.config import get_settings

BASE = '/api/v1/m4'


@pytest.fixture()
def synthetic(tmp_path, monkeypatch):
    monkeypatch.setenv('DATA_SOURCES_FILE', 'data/models_input/m4/sources.mock.yml')
    monkeypatch.setenv('STORE_DIR', str(tmp_path / 'm4_store'))
    monkeypatch.setenv('LLM_API_KEY', '')
    get_settings.cache_clear()
    yield TestClient(app)
    get_settings.cache_clear()


@pytest.fixture()
def real(tmp_path, monkeypatch):
    monkeypatch.setenv('DATA_SOURCES_FILE', 'data/models_input/m4/sources.real_m1.yml')
    monkeypatch.setenv('STORE_DIR', str(tmp_path / 'm4_store'))
    get_settings.cache_clear()
    yield TestClient(app)
    get_settings.cache_clear()


def test_health_and_meta(synthetic):
    r = synthetic.get(f'{BASE}/health')
    assert r.status_code == 200 and r.json()['solver'] and r.json()['data_loaded']
    meta = synthetic.get(f'{BASE}/scenarios/meta').json()
    assert 'min_cost' in meta['objectives'] and meta['reference_year'] == 2024


def test_predefined_scenarios_and_dashboard(synthetic):
    ids = {s['id'] for s in synthetic.get(f'{BASE}/scenarios').json() if s['is_predefined']}
    assert {'reference', 'stress'} <= ids
    d = synthetic.get(f'{BASE}/dashboard').json()
    assert d['data_status'] == 'MOCK' and d['kpis']['installed_capacity_mw'] > 0


def test_optimization_run_is_stored_and_comparable(synthetic):
    r = synthetic.post(f'{BASE}/optimization/run', json={'scenario_id': 'reference'})
    assert r.status_code == 201
    run = r.json()
    assert run['status'] == 'optimal' and run['feasible'] and run['data_status'] == 'MOCK'
    assert synthetic.get(f'{BASE}/optimization/{run["id"]}').json()['result']['results']['annual']
    assert any(x['id'] == run['id'] for x in synthetic.get(f'{BASE}/optimization').json())
    cmp = synthetic.post(f'{BASE}/comparison', json={'run_ids': [run['id']]}).json()
    assert cmp['runs'][0]['run_id'] == run['id']


def test_custom_scenario_crud_and_errors(synthetic):
    cfg = synthetic.get(f'{BASE}/scenarios/meta').json()['defaults']
    cfg['name'] = 'My scenario'
    created = synthetic.post(f'{BASE}/scenarios', json={'config': cfg})
    assert created.status_code == 201
    sid = created.json()['id']
    assert synthetic.get(f'{BASE}/scenarios/{sid}').status_code == 200
    assert synthetic.delete(f'{BASE}/scenarios/{sid}').status_code == 204
    assert synthetic.get(f'{BASE}/scenarios/{sid}').status_code == 404
    assert synthetic.delete(f'{BASE}/scenarios/reference').status_code == 403
    assert synthetic.post(f'{BASE}/optimization/run', json={}).status_code == 422
    assert synthetic.get(f'{BASE}/optimization/does-not-exist').status_code == 404
    assert synthetic.get(f'{BASE}/optimization/..%2Fetc').status_code in (404, 422)


def test_simulation_and_pareto(synthetic):
    assert synthetic.post(f'{BASE}/simulation/run', json={'scenario_id': 'reference'}).status_code == 201
    p = synthetic.post(f'{BASE}/optimization/pareto', json={'scenario_id': 'reference', 'points': 3})
    assert p.status_code == 201
    assert synthetic.post(f'{BASE}/optimization/pareto',
                          json={'scenario_id': 'reference', 'primary': 'min_cost', 'secondary': 'min_cost'}).status_code == 422


def test_agent_workflow_to_strategy_decision(synthetic):
    assert synthetic.get(f'{BASE}/agent/info').json()['llm_configured'] is False
    req = synthetic.post(f'{BASE}/agent/requests', json={
        'message': 'Plan the Tunisian electricity system from 2025 to 2035 at least cost with 30% renewables by 2035.'})
    assert req.status_code == 201
    body = req.json()
    for _ in range(3):  # answer clarification questions by accepting the proposed defaults
        if body['status'] != 'needs_clarification':
            break
        answers = {q['id']: 'accept' for q in body['questions']}
        body = synthetic.post(f"{BASE}/agent/requests/{body['id']}/message", json={'answers': answers}).json()
    assert body['status'] == 'awaiting_approval'
    done = synthetic.post(f"{BASE}/agent/requests/{body['id']}/approve", json={'approve': True})
    assert done.status_code == 200
    assert done.json()['status'] in ('pending_review', 'infeasible')
    if done.json()['status'] == 'pending_review':
        strategies = synthetic.get(f'{BASE}/strategies', params={'request_id': body['id']}).json()
        feasible = [s for s in strategies if s['status'] == 'pending_review']
        assert feasible
        sid = feasible[0]['id']
        assert synthetic.post(f'{BASE}/strategies/{sid}/reject', json={'reason': 'no'}).status_code == 422
        ok = synthetic.post(f'{BASE}/strategies/{sid}/approve', json={'comment': 'ok'})
        assert ok.status_code == 200 and ok.json()['is_reference']
        assert synthetic.get(f'{BASE}/strategies/reference').json()['id'] == sid
        assert synthetic.get(f'{BASE}/strategies/{sid}').json()['decisions']
        assert synthetic.get(f'{BASE}/decisions').json()


def test_store_rejects_unsafe_ids(synthetic):
    assert store.get('runs', '../x') is None
    assert store.delete('runs', '../x') is False


def test_real_m1_manifest_reads_real_m1_and_labels_it(real):
    d = real.get(f'{BASE}/data/sources').json()
    m1 = next(p for p in d['provenance'] if p['source'] == 'm1_demand_forecast')
    assert m1['data_status'] == 'REAL'
    assert d['overall_status'] == 'MIXED'  # reference system, technology assumptions and M3 are still MOCK


def test_infeasible_result_is_reported_not_fabricated(real):
    r = real.post(f'{BASE}/optimization/run', json={'scenario_id': 'reference'})
    assert r.status_code == 201
    run = r.json()
    assert run['status'] in ('optimal', 'infeasible')
    if run['status'] == 'infeasible':
        assert run['feasible'] is False and run['result'].get('message')
