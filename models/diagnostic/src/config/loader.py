"""
YAML configuration loader for TEI.

Purpose: load a run configuration (development / testing / etc.), validate
required keys, resolve relative paths against the TEI root, and expose a
single immutable-ish config object (`TeiConfig`) for the rest of the
pipeline to consume.

Inputs: path to a YAML config file (e.g. configs/testing.yaml).
Outputs: a `TeiConfig` instance with validated, typed fields.

Status: IMPLEMENTED for loading + basic validation. Does NOT implement
consumption of acquisition/analysis-specific keys by downstream modules
(those modules are themselves NOT IMPLEMENTED yet).
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

from .paths import PathGuard, PathSafetyError

TEI_ROOT = Path(__file__).resolve().parents[2]  # TEI/

REQUIRED_TOP_LEVEL_KEYS = ["run_mode", "logging_level", "output_dir", "network"]
VALID_RUN_MODES = {"offline", "integration", "historical_research"}


class ConfigError(Exception):
    """Raised when a configuration file is missing required keys or is
    otherwise invalid."""


@dataclass
class TeiConfig:
    run_mode: str
    logging_level: str
    output_dir: Path
    data_test_dir: Path
    network_enabled: bool
    simulated_responses_enabled: bool
    date_range_start: str
    date_range_end: str
    enabled_sources: list[str]
    max_articles: int
    llm_provider: str | None
    llm_model: str | None
    raw: dict[str, Any] = field(default_factory=dict)
    path_guard: PathGuard = field(default_factory=lambda: PathGuard(TEI_ROOT))

    def config_hash(self) -> str:
        import hashlib
        import json

        serializable = {k: v for k, v in self.raw.items()}
        blob = json.dumps(serializable, sort_keys=True, default=str).encode("utf-8")
        return hashlib.sha256(blob).hexdigest()[:16]


def _validate(raw: dict[str, Any], config_path: Path) -> None:
    missing = [k for k in REQUIRED_TOP_LEVEL_KEYS if k not in raw]
    if missing:
        raise ConfigError(
            f"Config {config_path} is missing required keys: {missing}"
        )
    if raw["run_mode"] not in VALID_RUN_MODES:
        raise ConfigError(
            f"Config {config_path} has invalid run_mode "
            f"'{raw['run_mode']}'. Must be one of {VALID_RUN_MODES}."
        )


def load_config(config_path: str | Path) -> TeiConfig:
    """Load and validate a YAML config file, returning a TeiConfig.

    Raises ConfigError if the file is missing, unreadable, or missing
    required keys. Never silently falls back to defaults for required keys.
    """
    config_path = Path(config_path)
    if not config_path.is_absolute():
        config_path = (TEI_ROOT / config_path).resolve()

    if not config_path.exists():
        raise ConfigError(f"Config file not found: {config_path}")

    with open(config_path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}

    _validate(raw, config_path)

    # Load .env (if present) so downstream code can read os.environ.
    env_path = TEI_ROOT / ".env"
    if env_path.exists():
        load_dotenv(env_path)

    guard = PathGuard(TEI_ROOT)
    try:
        output_dir = guard.resolve_write_path(raw["output_dir"])
        data_test_dir = guard.resolve_write_path(raw.get("data_test_dir", "data/test"))
    except PathSafetyError as exc:
        raise ConfigError(
            f"Config {config_path} specifies an output path outside the "
            f"TEI root, which is not allowed: {exc}"
        ) from exc

    network_cfg = raw.get("network", {})
    network_enabled = bool(network_cfg.get("enabled", False))
    simulated_responses_enabled = bool(network_cfg.get("simulated_responses", not network_enabled))

    date_range = raw.get("date_range", {})

    return TeiConfig(
        run_mode=raw["run_mode"],
        logging_level=raw["logging_level"],
        output_dir=output_dir,
        data_test_dir=data_test_dir,
        network_enabled=network_enabled,
        simulated_responses_enabled=simulated_responses_enabled,
        date_range_start=date_range.get("start", "2011-01-01"),
        date_range_end=date_range.get("end", "TO_VERIFY"),
        enabled_sources=raw.get("enabled_sources", []),
        max_articles=int(raw.get("max_articles", 0)),
        llm_provider=os.environ.get("TEIP_LLM_PROVIDER") or raw.get("llm", {}).get("provider"),
        llm_model=os.environ.get("TEIP_LLM_MODEL") or raw.get("llm", {}).get("model"),
        raw=raw,
    )
