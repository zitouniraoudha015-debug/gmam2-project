"""
Path-safety tests: verify TEI never writes outside TEI/, using the CLI's
actual config-driven output_dir resolution.
"""
import sys
from pathlib import Path

import pytest

TEI_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TEI_ROOT.parent))

from TEI.src.config import load_config, ConfigError  # noqa: E402


def test_testing_config_output_dir_stays_inside_tei_root():
    config = load_config(TEI_ROOT / "configs" / "testing.yaml")
    assert str(config.output_dir).startswith(str(TEI_ROOT))
    assert str(config.data_test_dir).startswith(str(TEI_ROOT))


def test_development_config_output_dir_stays_inside_tei_root():
    config = load_config(TEI_ROOT / "configs" / "development.yaml")
    assert str(config.output_dir).startswith(str(TEI_ROOT))


def test_config_with_escaping_output_dir_is_blocked(tmp_path):
    malicious_config = tmp_path / "malicious.yaml"
    malicious_config.write_text(
        """
run_mode: offline
logging_level: INFO
output_dir: ../../scripts/modele_M1
network:
  enabled: false
""",
        encoding="utf-8",
    )
    with pytest.raises(ConfigError):
        load_config(malicious_config)
