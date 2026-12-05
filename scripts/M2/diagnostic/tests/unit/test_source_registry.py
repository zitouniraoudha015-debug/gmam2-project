"""
Unit tests for src/source_registry (schema.py, registry.py).
"""
import sys
from pathlib import Path

import pytest

TEI_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TEI_ROOT.parent))

from TEI.src.source_registry import SourceRegistry, RegistryError  # noqa: E402


def test_real_sources_yaml_is_valid():
    registry = SourceRegistry.from_yaml(TEI_ROOT / "configs" / "sources.yaml")
    assert len(registry.entries) > 0
    for entry in registry.entries:
        assert entry.status == "PLANNED"


def test_registry_rejects_missing_required_field(tmp_path):
    bad_yaml = tmp_path / "bad_sources.yaml"
    bad_yaml.write_text(
        "sources:\n  - source_id: x\n    name: Bad Source\n", encoding="utf-8"
    )
    with pytest.raises(RegistryError):
        SourceRegistry.from_yaml(bad_yaml)


def test_registry_rejects_invalid_access_type(tmp_path):
    bad_yaml = tmp_path / "bad_access_type.yaml"
    bad_yaml.write_text(
        """
sources:
  - source_id: x
    name: Bad Source
    category: climate
    access_type: NOT_A_VALID_TYPE
    endpoint_or_url: http://example.com
    auth: none
    env_var_name: ""
    expected_variables: "x"
    native_frequency: daily
    units: x
    geographic_coverage: x
    expected_start: TO_VERIFY
    license_or_terms_note: x
    robots_txt_status: TO_CHECK
    reliability_tier: 1
    status: PLANNED
    notes: ""
""",
        encoding="utf-8",
    )
    with pytest.raises(RegistryError):
        SourceRegistry.from_yaml(bad_yaml)


def test_registry_to_csv_roundtrip(tmp_path):
    registry = SourceRegistry.from_yaml(TEI_ROOT / "configs" / "sources.yaml")
    out_path = tmp_path / "source_registry.csv"
    registry.to_csv(out_path)
    assert out_path.exists()
    content = out_path.read_text(encoding="utf-8")
    assert "source_id" in content.splitlines()[0]


def test_registry_by_category_filters_correctly():
    registry = SourceRegistry.from_yaml(TEI_ROOT / "configs" / "sources.yaml")
    climate_sources = registry.by_category("climate")
    assert len(climate_sources) > 0
    assert all(e.category == "climate" for e in climate_sources)
