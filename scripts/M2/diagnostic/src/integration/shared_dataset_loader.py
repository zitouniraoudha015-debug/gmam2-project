"""
Shared internal schema for adapter outputs.

Purpose: define the common record/dataset shape that every adapter
(m1_adapter, m2_adapter, m3_adapter) must return, so downstream code never
has to special-case a component's native column names.

Fields per record: variable, value, unit, timestamp, frequency, data_type,
source_path, provenance.

Status: IMPLEMENTED.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path


class DataType(str, Enum):
    OBSERVED = "OBSERVED"
    PREDICTED = "PREDICTED"
    OPTIMIZED = "OPTIMIZED"
    SIMULATED = "SIMULATED"
    DERIVED = "DERIVED"


class LoadStatus(str, Enum):
    OK = "OK"
    MISSING = "MISSING"  # source file not found
    PARTIAL = "PARTIAL"  # file found, but quality concerns noted (see notes)
    ERROR = "ERROR"  # file found but could not be parsed


@dataclass
class CommonRecord:
    variable: str
    value: float | None
    unit: str
    timestamp: str  # ISO date string, native resolution preserved
    frequency: str  # e.g. "monthly", "annual"
    data_type: DataType
    source_path: str
    provenance: str  # free-text: which component/file/column this came from


@dataclass
class CommonDataset:
    status: LoadStatus
    records: list[CommonRecord] = field(default_factory=list)
    source_path: str | None = None
    notes: list[str] = field(default_factory=list)

    @classmethod
    def missing(cls, source_path: str | Path, reason: str) -> "CommonDataset":
        return cls(
            status=LoadStatus.MISSING,
            records=[],
            source_path=str(source_path),
            notes=[reason],
        )
