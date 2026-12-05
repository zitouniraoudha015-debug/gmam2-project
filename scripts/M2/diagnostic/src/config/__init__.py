"""
TEI configuration package.

Purpose: load and validate YAML run configurations, resolve run modes
(offline / integration / historical research), and expose a single
`TeiConfig` object to the rest of the pipeline.

Status: IMPLEMENTED (loader + path safety only). Does not implement any
acquisition, NLP, or analysis configuration consumption beyond exposing the
parsed values.
"""
from .loader import TeiConfig, load_config, ConfigError
from .paths import PathGuard, PathSafetyError

__all__ = ["TeiConfig", "load_config", "ConfigError", "PathGuard", "PathSafetyError"]
