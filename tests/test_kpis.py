"""Sanity checks on the processed data. Run with: pytest"""
from pathlib import Path
import sys
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import compute_kpis  # noqa: E402

PANEL = pd.read_csv(ROOT / "data/processed/tunisia_energy_panel.csv", index_col="year")
KPIS = pd.read_csv(ROOT / "data/processed/kpis_annual.csv", index_col="year")


def test_every_year_present_no_gaps():
    assert list(PANEL.index) == list(range(2000, 2026))
    assert list(KPIS.index) == list(range(2000, 2026))


def test_no_missing_values():
    assert not PANEL.isna().any().any()
    assert not KPIS.isna().any().any()


def test_six_kpis_match_definitions():
    assert list(KPIS.columns) == [m["id"] for m in compute_kpis.KPI_META]
    assert len(KPIS.columns) == 6


@pytest.mark.parametrize("col", ["gas_fleet_utilisation", "load_factor", "renewables_share"])
def test_shares_are_valid_percentages(col):
    assert KPIS[col].between(0, 100).all()


def test_import_dependence_is_demand_minus_generation():
    expected = (PANEL.demand_gwh - PANEL.generation_gwh) / PANEL.demand_gwh * 100
    assert (KPIS.import_dependence - expected).abs().max() < 0.01


def test_load_factor_formula_on_known_year():
    # 2025: 24,900 GWh demand, 4,837 MW peak -> 58.8 %
    assert KPIS.loc[2025, "load_factor"] == pytest.approx(58.77, abs=0.05)


def test_generation_balance():
    # gas + renewables cannot exceed total generation by more than rounding
    assert (PANEL.gen_gas_gwh + PANEL.renewables_gwh <= PANEL.generation_gwh * 1.01).all()


def test_renewable_sources_sum_to_total():
    parts = PANEL.gen_wind_gwh + PANEL.gen_solar_gwh + PANEL.gen_hydro_gwh + PANEL.gen_bio_other_gwh
    assert (parts - PANEL.renewables_gwh).abs().max() < 0.5


def test_peers_file():
    peers = pd.read_csv(ROOT / "data/processed/peers_carbon_intensity.csv")
    assert len(peers) == 13 and peers.country_name.is_unique and "Tunisia" in set(peers.country_name)
    assert peers.value.gt(0).all() and peers.year.between(2020, 2025).all()
    tn = peers.set_index("country_name").loc["Tunisia"]
    assert tn.value == pytest.approx(KPIS.carbon_intensity[int(tn.year)], abs=0.1)  # same figure as the panel


def test_each_kpi_has_a_chart_type():
    assert set(compute_kpis.CHARTS) == {m["id"] for m in compute_kpis.KPI_META}
    assert len(set(compute_kpis.CHARTS.values())) == 6          # six different chart types


def test_dashboard_data_in_sync_with_csv():
    import json
    js = (ROOT / "dashboard/data/kpis.js").read_text()
    data = json.loads(js[js.index("{"): js.rindex("}") + 1])
    for k in data["kpis"]:
        assert k["values"] == pytest.approx(KPIS[k["id"]].tolist())
