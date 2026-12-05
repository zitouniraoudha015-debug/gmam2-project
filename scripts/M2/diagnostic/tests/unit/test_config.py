"""
Unit tests for src/config (loader.py, paths.py).
"""
import sys
from pathlib import Path

import pytest

TEI_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TEI_ROOT.parent))

from TEI.src.config import load_config, ConfigError, PathGuard, PathSafetyError  # noqa: E402


def test_load_testing_config_succeeds():
    config = load_config(TEI_ROOT / "configs" / "testing.yaml")
    assert config.run_mode == "offline"
    assert config.network_enabled is False
    assert config.date_range_start == "2024-01-01"


def test_load_missing_config_raises():
    with pytest.raises(ConfigError):
        load_config(TEI_ROOT / "configs" / "does_not_exist.yaml")


def test_load_config_missing_required_key(tmp_path):
    bad_config = tmp_path / "bad.yaml"
    bad_config.write_text("run_mode: offline\n", encoding="utf-8")
    with pytest.raises(ConfigError):
        load_config(bad_config)


def test_load_config_invalid_run_mode(tmp_path):
    bad_config = tmp_path / "bad_mode.yaml"
    bad_config.write_text(
        "run_mode: not_a_real_mode\nlogging_level: INFO\noutput_dir: outputs/test\nnetwork:\n  enabled: false\n",
        encoding="utf-8",
    )
    with pytest.raises(ConfigError):
        load_config(bad_config)


def test_config_hash_is_deterministic():
    c1 = load_config(TEI_ROOT / "configs" / "testing.yaml")
    c2 = load_config(TEI_ROOT / "configs" / "testing.yaml")
    assert c1.config_hash() == c2.config_hash()


def test_path_guard_allows_inside_root():
    guard = PathGuard(TEI_ROOT)
    resolved = guard.resolve_write_path("outputs/test/example.txt")
    assert str(resolved).startswith(str(TEI_ROOT))


def test_path_guard_blocks_outside_root():
    guard = PathGuard(TEI_ROOT)
    with pytest.raises(PathSafetyError):
        guard.resolve_write_path("../scripts/modele_M1/should_not_write_here.csv")


def test_path_guard_blocks_absolute_outside_path():
    guard = PathGuard(TEI_ROOT)
    with pytest.raises(PathSafetyError):
        guard.resolve_write_path(TEI_ROOT.parent / "scripts" / "modele_M1" / "evil.csv")
