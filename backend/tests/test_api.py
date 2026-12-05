from fastapi.testclient import TestClient
from backend.app.main import app
client=TestClient(app)
def test_health():
 r=client.get('/api/v1/health');assert r.status_code==200;assert r.json()['storage']=='csv-json'
def test_demo_dashboard():
 r=client.get('/api/v1/dashboard');assert r.status_code==200;assert r.json()['demo'] is True
def test_missing_model_execution_does_not_fabricate():
 r=client.post('/api/v1/scenarios',json={'target_year':2035,'budget':30,'co2_reduction_pct':35,'min_renewables_pct':45,'import_cap_pct':20});assert r.status_code==200;assert r.json()['run']['status']=='NEEDS_INPUT'
def test_bad_whatif_range():
 r=client.post('/api/v1/whatif',json={'temperature_delta_c':99});assert r.status_code==422

def test_m1_historical_from_csv():
 r=client.get('/api/v1/forecast/history')
 assert r.status_code==200
 payload=r.json()
 assert payload['demo'] is False
 assert len(payload['points'])>=24
 assert payload['points'][0]['demand_gwh'] is not None

def test_m1_factor_registry():
 # The What-If engine is weather-only by design: GDP per capita and population were removed from the scenario
 # controls because M1's history is too short to estimate their effect independently (see README).
 r=client.get('/api/v1/whatif/factors')
 assert r.status_code==200
 factors=r.json()['factors']
 assert {f['factor'] for f in factors} == {
     'temp_mean','cdd_18','hdd_18','heatwave_days','precipitation_mm'}
 assert all(f['editable'] for f in factors)
 assert not {'population','gdp_pc_constant_usd'} & {f['factor'] for f in factors}
