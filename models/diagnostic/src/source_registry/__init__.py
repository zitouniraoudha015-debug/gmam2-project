"""
Source registry package.

Purpose: load configs/sources.yaml, validate each entry against the
required schema, and expose it as a list of SourceEntry objects and/or a
DataFrame-like export to outputs/source_registry.csv.

Status: IMPLEMENTED (schema + loader + CSV export). Does not implement
robots.txt checking itself (see src/fetch/) — only records the
`robots_txt_status` field as declared in the registry.
"""
from .schema import SourceEntry, REQUIRED_FIELDS, VALID_ACCESS_TYPES, VALID_RELIABILITY_TIERS, VALID_STATUSES
from .registry import SourceRegistry, RegistryError

__all__ = [
    "SourceEntry",
    "REQUIRED_FIELDS",
    "VALID_ACCESS_TYPES",
    "VALID_RELIABILITY_TIERS",
    "VALID_STATUSES",
    "SourceRegistry",
    "RegistryError",
]
