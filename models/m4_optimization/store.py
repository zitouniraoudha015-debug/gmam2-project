"""Small JSON-file store (TEIP is CSV/JSON based: no database).

One JSON document per record under `data/models_output/m4/app_runs/<collection>/<id>.json`.
Writes are atomic (temp file + rename) and serialised by a process-wide lock.
"""
from __future__ import annotations

import json
import os
import re
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .config import get_settings

_lock = threading.RLock()
_SAFE_ID = re.compile(r"^[A-Za-z0-9_.-]{1,80}$")
COLLECTIONS = ("scenarios", "runs", "requests", "strategies", "decisions")


def new_id() -> str:
    return uuid.uuid4().hex


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _dir(collection: str) -> Path:
    if collection not in COLLECTIONS:
        raise ValueError(f"Unknown collection {collection!r}")
    d = get_settings().store_path / collection
    d.mkdir(parents=True, exist_ok=True)
    return d


def _path(collection: str, doc_id: str) -> Path:
    if not _SAFE_ID.match(str(doc_id)):
        raise KeyError(doc_id)
    return _dir(collection) / f"{doc_id}.json"


def put(collection: str, doc: dict) -> dict:
    """Insert or replace a document (must contain an `id`)."""
    path = _path(collection, doc["id"])
    tmp = path.with_suffix(f".{uuid.uuid4().hex[:6]}.tmp")
    with _lock:
        tmp.write_text(json.dumps(doc, default=str, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, path)
    return doc


def get(collection: str, doc_id: str) -> dict | None:
    try:
        path = _path(collection, doc_id)
    except KeyError:
        return None
    with _lock:
        if not path.is_file():
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return None


def delete(collection: str, doc_id: str) -> bool:
    try:
        path = _path(collection, doc_id)
    except KeyError:
        return False
    with _lock:
        if path.is_file():
            path.unlink()
            return True
    return False


def all_docs(collection: str, sort_key: str = "created_at", reverse: bool = True) -> list[dict]:
    out = []
    with _lock:
        for p in _dir(collection).glob("*.json"):
            try:
                out.append(json.loads(p.read_text(encoding="utf-8")))
            except (json.JSONDecodeError, OSError):
                continue
    return sorted(out, key=lambda d: str(d.get(sort_key) or ""), reverse=reverse)


def append_line(name: str, entry: dict) -> None:
    """Append one JSON line to a ledger file (used for the LLM call ledger)."""
    p = get_settings().store_path / name
    with _lock, p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, default=str, ensure_ascii=False) + "\n")


def read_lines(name: str) -> list[dict]:
    p = get_settings().store_path / name
    if not p.is_file():
        return []
    rows = []
    with _lock:
        for line in p.read_text(encoding="utf-8").splitlines():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return rows
