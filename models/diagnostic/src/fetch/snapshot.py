"""
Raw snapshot writer.

Purpose: persist raw fetch responses to TEI/data/raw/ with full provenance:
source URL, retrieval timestamp (UTC), content hash (sha256), and the
declared fetch status. This is what allows later re-verification of any
claim derived from fetched content.

Status: IMPLEMENTED. Writes content + a sidecar metadata JSON file.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass
class SnapshotMetadata:
    url: str
    retrieved_at_utc: str
    content_sha256: str
    fetch_status: str
    content_type: str | None = None
    http_status_code: int | None = None


class SnapshotWriter:
    """Writes raw content + a sidecar metadata JSON file under a given raw
    data directory. Snapshots are versioned by retrieval timestamp so a
    repeated fetch of the same URL never overwrites a prior snapshot.

    Status: IMPLEMENTED.
    """

    def __init__(self, raw_dir: Path):
        self.raw_dir = Path(raw_dir)

    @staticmethod
    def content_hash(content: bytes) -> str:
        return hashlib.sha256(content).hexdigest()

    @staticmethod
    def _slugify(url: str) -> str:
        slug = re.sub(r"[^A-Za-z0-9._-]+", "_", url)
        return slug[:120].strip("_") or "snapshot"

    def write(
        self,
        url: str,
        content: bytes,
        fetch_status: str,
        content_type: str | None = None,
        http_status_code: int | None = None,
        file_extension: str = ".bin",
    ) -> SnapshotMetadata:
        """Write `content` under raw_dir, with a timestamped filename derived
        from the URL, plus a sidecar `<name>.meta.json` with full provenance.
        Creates raw_dir if it does not exist. Never silently overwrites an
        existing snapshot (timestamp in filename guarantees uniqueness at
        second resolution; a colliding call within the same second raises).
        """
        self.raw_dir.mkdir(parents=True, exist_ok=True)

        retrieved_at = datetime.now(timezone.utc)
        timestamp = retrieved_at.strftime("%Y%m%dT%H%M%SZ")
        content_sha = self.content_hash(content)
        base_name = f"{self._slugify(url)}__{timestamp}"

        content_path = self.raw_dir / f"{base_name}{file_extension}"
        meta_path = self.raw_dir / f"{base_name}.meta.json"

        if content_path.exists() or meta_path.exists():
            raise FileExistsError(
                f"Refusing to overwrite existing snapshot files: "
                f"{content_path} / {meta_path}"
            )

        content_path.write_bytes(content)

        metadata = SnapshotMetadata(
            url=url,
            retrieved_at_utc=retrieved_at.isoformat(),
            content_sha256=content_sha,
            fetch_status=fetch_status,
            content_type=content_type,
            http_status_code=http_status_code,
        )
        meta_path.write_text(
            json.dumps(asdict(metadata), indent=2), encoding="utf-8"
        )
        return metadata

