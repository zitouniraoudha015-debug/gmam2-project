"""
Unit tests for src/integration adapters (m1_adapter, m2_adapter, m3_adapter),
focusing on MISSING-dataset behavior and basic schema mapping using
synthetic fixtures (never real data claims).
"""
import sys
from pathlib import Path

TEI_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TEI_ROOT.parent))

from TEI.src.integration import (  # noqa: E402
    load_m1_demand,
    load_m2_consumption,
    load_m3_benchmark,
    load_m3_production,
)
from TEI.src.integration.shared_dataset_loader import LoadStatus  # noqa: E402

FIXTURES = TEI_ROOT / "tests" / "fixtures"


def test_m1_adapter_missing_file_returns_missing_status():
    result = load_m1_demand(TEI_ROOT / "data" / "test" / "does_not_exist.csv")
    assert result.status == LoadStatus.MISSING
    assert result.records == []


def test_m1_adapter_loads_fixture_and_tags_provisional():
    result = load_m1_demand(FIXTURES / "m1_master_monthly_sample.csv")
    assert result.status == LoadStatus.OK
    demand_records = [r for r in result.records if r.variable == "electricity_demand"]
    assert len(demand_records) == 3
    provisional_records = [r for r in demand_records if "[PROVISIONAL]" in r.provenance]
    assert len(provisional_records) == 1


def test_m2_adapter_missing_file_returns_missing_status():
    result = load_m2_consumption(TEI_ROOT / "data" / "test" / "does_not_exist.csv")
    assert result.status == LoadStatus.MISSING


def test_m2_adapter_loads_fixture():
    result = load_m2_consumption(FIXTURES / "m2_consumption_sample.csv")
    assert result.status == LoadStatus.OK
    assert len(result.records) == 2
    assert result.records[0].unit == "GWh"


def test_m3_production_always_missing_by_design():
    result = load_m3_production(FIXTURES / "m3_country_benchmark_sample.csv")
    assert result.status == LoadStatus.MISSING
    assert "international country benchmark" in result.notes[0]


def test_m3_benchmark_loads_fixture():
    result = load_m3_benchmark(FIXTURES / "m3_country_benchmark_sample.csv")
    assert result.status == LoadStatus.OK
    assert len(result.records) == 1
    assert result.records[0].frequency == "annual"
