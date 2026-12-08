"""M4 inputs must agree with the real TEIP data they are meant to represent."""
import pandas as pd
import pytest
import yaml

from models.m4_optimization.config import BACKEND_ROOT, get_settings
from models.m4_optimization.data_integration import calibrate, steg_extract
from models.m4_optimization.data_integration.repository import load_inputs
from models.m4_optimization.modeling.demand import DemandPathwayError, build_demand_pathway
from models.m4_optimization.scenarios.predefined import predefined_scenarios

ASSUMPTIONS = BACKEND_ROOT / 'data/models_input/m4/assumptions'


@pytest.fixture()
def default_manifest(monkeypatch):
    monkeypatch.setenv('DATA_SOURCES_FILE', 'data/models_input/m4/sources.yml')
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def _params():
    return yaml.safe_load((ASSUMPTIONS / 'system_parameters.yml').read_text(encoding='utf-8'))['parameters']


def test_derived_parameters_match_the_steg_report():
    """If the STEG facts or M1 change, this fails until the parameters are re-derived."""
    d, p = calibrate.derive(), _params()
    assert p['network_loss_factor']['value'] == pytest.approx(d['network_loss_factor']['value'], abs=0.002)
    assert p['peak_to_average_ratio']['value'] == pytest.approx(d['peak_to_average_ratio']['value'], abs=0.01)
    assert p['default_max_import_share']['value'] == pytest.approx(d['default_max_import_share']['value'], abs=0.005)
    assert p['default_demand_growth_pct']['value'] == pytest.approx(
        d['demand_growth_reference_pct']['steg_grid_injection_2019_2025'], abs=0.1)
    gas = pd.read_csv(ASSUMPTIONS / 'technology_assumptions.csv').set_index('technology')
    assert gas.loc['gas', 'emission_factor_t_per_mwh'] == pytest.approx(
        d['gas_emission_factor_t_per_mwh']['value'], abs=0.002)
    assert p['network_loss_factor']['data_status'] == 'derived'


def test_m1_is_domestic_generation_not_consumption():
    """The scope on which the loss factor and the reference fleet rest: M1 ~ STEG national production."""
    gaps = calibrate.derive()['m1_scope_check']['gap_pct_by_year']
    assert all(abs(g) < 2.0 for g in gaps.values()), gaps


def test_steg_capacity_components_add_up_to_the_published_total():
    t = steg_extract.load()
    for y in (2024, 2025):
        r = t.loc[y]
        parts = (r.cap_combined_cycle_mw + r.cap_gas_turbine_mw + r.cap_steam_mw + r.cap_wind_mw + r.cap_hydro_mw
                 + r.cap_solar_steg_mw + r.cap_solar_authorisation_mw + r.cap_solar_concession_mw)
        assert parts == pytest.approx(r.cap_total_mw, abs=1.0)


def test_model_reproduces_observed_2025_where_data_is_real(default_manifest):
    """Back-test: existing fleet, observed demand. What the model does not reproduce exactly (import price, wind/hydro capacity
    factors) is reported by the backcast, not hidden here."""
    b = calibrate.backcast(2025)
    assert abs(b['supply_requirement_gwh']['gap_pct']) < 3, 'requirement must match grid injection'
    assert abs(b['gas_plus_imports_gwh']['gap_pct']) < 3, 'thermal + imported energy must match'
    assert abs(b['peak_mw']['model'] / b['peak_mw']['observed'] - 1) < 0.06
    assert b['unserved_gwh'] == 0


def test_reference_fleet_is_the_observed_steg_fleet(default_manifest):
    ref = load_inputs().reference.technologies.set_index('technology')
    assert ref.loc['gas', 'installed_capacity_mw'] == pytest.approx(5645.0)
    assert ref.loc['hydro', 'installed_capacity_mw'] == pytest.approx(62.0)
    assert ref.loc['wind', 'installed_capacity_mw'] == pytest.approx(228.0)
    assert ref.loc['solar', 'installed_capacity_mw'] == pytest.approx(48.2)


def test_cagr_needs_a_real_trend():
    """One year-over-year change is not a trend (the old code labelled it a 3-year CAGR)."""
    from models.m4_optimization.modeling.demand import _cagr
    assert _cagr(pd.Series({2025: 100.0, 2026: 99.0})) is None
    assert _cagr(pd.Series({2023: 100.0, 2024: 102.0, 2025: 104.0, 2026: 106.0})) == pytest.approx(
        (106.0 / 100.0) ** (1 / 3) - 1)


def test_demand_growth_falls_back_to_the_explicit_default(default_manifest, monkeypatch):
    """Independent of how many complete forecast years the M1 file has: with no trend available, the explicit
    default is used, and with no default either M4 refuses to invent a growth rate."""
    from models.m4_optimization.modeling import demand as demand_mod
    monkeypatch.setattr(demand_mod, '_cagr', lambda annual, years=3: None)
    bundle, sc = load_inputs(), predefined_scenarios()['reference']
    _, meta = build_demand_pathway(bundle.demand, sc, fallback_growth_pct=1.5)
    assert meta['extrapolation_growth_source'].startswith('default_demand_growth_pct')
    assert meta['extrapolation_growth_pct'] == pytest.approx(1.5)
    with pytest.raises(DemandPathwayError, match='Cannot extrapolate'):
        build_demand_pathway(bundle.demand, sc, fallback_growth_pct=None)


def test_default_reference_scenario_is_feasible_with_calibrated_inputs(default_manifest):
    from models.m4_optimization.modeling.system import build_system_inputs
    from models.m4_optimization.optimization.engine import run_optimization
    inp = build_system_inputs(load_inputs(), predefined_scenarios()['reference'])
    assert inp.years[0] == 2027
    assert run_optimization(inp, diagnose=False)['status'] == 'optimal'


def test_predefined_scenarios_solve_or_say_why_not(default_manifest):
    """Every predefined scenario either solves, is infeasible WITH a diagnosis, or is rejected with a clear message
    (the Stress scenario needs M1 prediction intervals, which the real M1 file may not contain). Never a crash or
    a solver error. The Reference scenario must solve."""
    from models.m4_optimization.modeling.system import build_system_inputs
    from models.m4_optimization.optimization.engine import run_optimization
    bundle = load_inputs()
    for name, sc in predefined_scenarios().items():
        try:
            r = run_optimization(build_system_inputs(bundle, sc), diagnose=True)
        except DemandPathwayError as exc:
            assert 'prediction intervals' in str(exc), f'{name}: {exc}'
            assert name != 'reference'
            continue
        assert r['status'] in ('optimal', 'infeasible'), f'{name}: {r["status"]} {r.get("message")}'
        if r['status'] == 'infeasible':
            assert r['message'], f'{name}: infeasible without a diagnosis'
        if name == 'reference':
            assert r['status'] == 'optimal', r.get('message')


def test_interval_scenarios_never_receive_missing_demand(default_manifest, monkeypatch):
    """With intervals available for some forecast months only, missing bounds are imputed and flagged."""
    from models.m4_optimization.modeling import demand as demand_mod
    bundle = load_inputs()
    monthly = bundle.demand.monthly.copy()
    forecast_rows = monthly.index[monthly['is_forecast'] & (monthly['m1_kind'] != 'observed')]
    half = len(forecast_rows) // 2
    monthly.loc[forecast_rows[:half], 'upper_80'] = monthly['forecast_gwh'] * 1.05
    monthly.loc[forecast_rows[half:], 'upper_80'] = float('nan')  # independent of whether real M1 has intervals
    monkeypatch.setattr(bundle.demand, 'monthly', monthly)
    sc = predefined_scenarios()['stress']
    df, meta = demand_mod.build_demand_pathway(bundle.demand, sc, fallback_growth_pct=1.5)
    assert not df['demand_gwh'].isna().any()
    assert meta['interval_ratio_used'] == pytest.approx(1.05, abs=0.001)
