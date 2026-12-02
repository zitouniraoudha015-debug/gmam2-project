"""Central configuration for the TEIP M4 module.

Settings are read from environment variables (optionally from the repository-root
`.env`). Paths are resolved against the repository root; inputs live in
`data/models_input/m4/` and every produced result in `data/models_output/m4/`.
"""
from __future__ import annotations

import logging
from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Repository root (models/m4_optimization/config.py -> parents[2])
BACKEND_ROOT = Path(__file__).resolve().parents[2]

logger = logging.getLogger("m4.config")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BACKEND_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- Application ---------------------------------------------------
    app_env: str = Field(default="development", description="development | test | production")
    app_name: str = "TEIP M4 Energy Planning"
    log_level: str = "INFO"

    # --- Data -------------------------------------------------------------
    # YAML manifest that declares where each input lives and whether it is MOCK or REAL.
    data_sources_file: str = "data/models_input/m4/sources.yml"

    # --- Storage (JSON files, no database) ----------------------------------
    store_dir: str = "data/models_output/m4/app_runs"

    # --- LLM provider (OpenAI-compatible API, e.g. OpenRouter) --------------------
    llm_provider: str = "openrouter"
    llm_base_url: str = "https://openrouter.ai/api/v1"
    llm_api_key: str = ""
    llm_model: str = ""
    llm_fallback_models: str = ""          # comma-separated, OpenRouter fallback routing
    llm_reasoning_effort: str = "none"     # none (disable reasoning) | low | medium | high | "" (provider default)
    llm_max_tokens: int = 4000             # includes reasoning tokens of reasoning models
    llm_daily_call_limit: int = 45         # 0 = unlimited; protects free-tier quotas
    llm_timeout_seconds: float = 60.0
    llm_temperature: float = 0.1

    # --- Optimization -------------------------------------------------------
    solver_name: str = "appsi_highs"
    solver_time_limit_seconds: float = 120.0

    @field_validator("app_env")
    @classmethod
    def _env(cls, v: str) -> str:
        v = v.lower().strip()
        if v not in {"development", "test", "production"}:
            raise ValueError("APP_ENV must be development, test or production")
        return v

    # ------------------------------------------------------------------
    def resolve_path(self, value: str) -> Path:
        p = Path(value)
        return p if p.is_absolute() else (BACKEND_ROOT / p).resolve()

    @property
    def data_sources_path(self) -> Path:
        return self.resolve_path(self.data_sources_file)

    @property
    def store_path(self) -> Path:
        p = self.resolve_path(self.store_dir)
        p.mkdir(parents=True, exist_ok=True)
        return p

    @property
    def llm_configured(self) -> bool:
        return bool(self.llm_api_key and self.llm_model and self.llm_base_url)


@lru_cache
def get_settings() -> Settings:
    return Settings()
