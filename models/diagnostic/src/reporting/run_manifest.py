"""
Run manifest writer.

Purpose: produce outputs/run_manifest.json (or outputs/test/run_manifest.json
in test mode) describing a pipeline run: run_id, mode, config hash,
timestamps, status, warnings, and per-source statuses.

Status: IMPLEMENTED.
"""
from __future__ import annotations

import json
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class RunManifest:
    run_id: str
    mode: str
    config_hash: str
    started_at: str
    finished_at: str | None = None
    status: str = "RUNNING"  # RUNNING | SUCCESS | PARTIAL | FAILED
    warnings: list[str] = field(default_factory=list)
    source_statuses: dict[str, str] = field(default_factory=dict)
    command: str = ""

    @classmethod
    def start(cls, mode: str, config_hash: str, command: str) -> "RunManifest":
        return cls(
            run_id=str(uuid.uuid4()),
            mode=mode,
            config_hash=config_hash,
            started_at=_now_iso(),
            command=command,
        )

    def add_warning(self, message: str) -> None:
        self.warnings.append(message)

    def set_source_status(self, source_id: str, status: str) -> None:
        self.source_statuses[source_id] = status

    def finish(self, status: str) -> None:
        self.finished_at = _now_iso()
        self.status = status

    def write(self, path: str | Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(asdict(self), f, indent=2)
        return path
