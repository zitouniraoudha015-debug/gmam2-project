"""
Source registry loader.

Purpose: load configs/sources.yaml, validate every entry via schema.py, and
provide `.to_csv()` to materialize outputs/source_registry.csv.

Status: IMPLEMENTED.
"""
from __future__ import annotations

import csv
from pathlib import Path

import yaml

from .schema import SourceEntry, REQUIRED_FIELDS


class RegistryError(Exception):
    """Raised when sources.yaml is missing, malformed, or contains entries
    that fail schema validation."""


class SourceRegistry:
    def __init__(self, entries: list[SourceEntry]):
        self.entries = entries

    @classmethod
    def from_yaml(cls, path: str | Path) -> "SourceRegistry":
        path = Path(path)
        if not path.exists():
            raise RegistryError(f"sources.yaml not found at {path}")

        with open(path, "r", encoding="utf-8") as f:
            raw = yaml.safe_load(f) or {}

        raw_entries = raw.get("sources", [])
        if not raw_entries:
            raise RegistryError(f"No 'sources' list found in {path}")

        entries = []
        all_errors = []
        for raw_entry in raw_entries:
            missing = [k for k in REQUIRED_FIELDS if k not in raw_entry]
            if missing:
                all_errors.append(
                    f"Entry {raw_entry.get('source_id', '<unknown>')} missing "
                    f"fields: {missing}"
                )
                continue
            entry = SourceEntry(**{k: raw_entry[k] for k in REQUIRED_FIELDS})
            all_errors.extend(entry.validate())
            entries.append(entry)

        if all_errors:
            raise RegistryError(
                "Source registry validation failed:\n" + "\n".join(all_errors)
            )

        return cls(entries)

    def to_csv(self, out_path: str | Path) -> Path:
        out_path = Path(out_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=REQUIRED_FIELDS)
            writer.writeheader()
            for entry in self.entries:
                writer.writerow(entry.__dict__)
        return out_path

    def by_category(self, category: str) -> list[SourceEntry]:
        return [e for e in self.entries if e.category == category]

    def by_status(self, status: str) -> list[SourceEntry]:
        return [e for e in self.entries if e.status == status]
