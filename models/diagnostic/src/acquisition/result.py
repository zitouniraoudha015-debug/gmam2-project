"""
Shared acquisition result type.

Purpose: a common return shape for every acquisition adapter (economic,
energy_markets, geopolitical, local_sources), independent of the
CommonDataset schema used by src/integration (which is specifically for
M1/M2/M3 electricity data). Acquisition adapters deal with raw/semi-raw
external records and must report an honest per-call status instead of
raising on expected "no data" conditions.

Status: IMPLEMENTED.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class AcquisitionStatus(str, Enum):
    SUCCESS = "SUCCESS"
    PARTIAL = "PARTIAL"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"
    UNAVAILABLE = "UNAVAILABLE"


@dataclass
class AcquisitionResult:
    source_id: str
    status: AcquisitionStatus
    records: list[dict[str, Any]] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    error_message: str | None = None
    raw_snapshot_paths: list[str] = field(default_factory=list)

    @classmethod
    def failed(cls, source_id: str, error_message: str) -> "AcquisitionResult":
        return cls(
            source_id=source_id,
            status=AcquisitionStatus.FAILED,
            error_message=error_message,
        )

    @classmethod
    def unavailable(cls, source_id: str, reason: str) -> "AcquisitionResult":
        return cls(
            source_id=source_id,
            status=AcquisitionStatus.UNAVAILABLE,
            warnings=[reason],
        )
