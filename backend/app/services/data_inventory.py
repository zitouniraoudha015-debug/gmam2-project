"""Read-only inventory of the project's data directory."""
from __future__ import annotations

import csv
import io
import os
import re
import stat as file_stat
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

DATA_ROOT = Path(__file__).resolve().parents[3] / "data"
ROOT_FOLDERS = ("main_dashboard", "models_input", "models_output", "validated")
FORMATS = {
    ".csv", ".xlsx", ".json", ".jsonl", ".yml", ".yaml", ".md", ".txt", ".pdf",
    ".png", ".jpg", ".webp", ".sqlite", ".sqlite3", ".bin", ".pickle", ".joblib", ".log",
}
INTERNAL_FORMATS = {".sqlite", ".sqlite3", ".bin", ".pickle", ".joblib", ".log"}
SAMPLE_MARKER = re.compile(r"(?:^|[._-])(?:demo|mock|synthetic)(?:$|[._-])")
RUN_MARKERS = {"app_runs", "runs"}
RUN_RECORDS = {"run_manifest.json", "run_info_fusion.json", "run_info_stl.json"}
PREVIEW_BYTES = 512 * 1024
PREVIEW_ROWS = 12
PREVIEW_COLUMNS = 24


def _category(relative: PurePosixPath) -> str:
    group, *parts = relative.parts
    if group == "validated":
        return "samples"
    if relative.suffix.lower() in INTERNAL_FORMATS or ("scraped_data" in parts and relative.suffix.lower() == ".jsonl"):
        return "storage"
    if group == "main_dashboard":
        return "sources"
    if group == "models_input":
        return "corpus" if parts[0] == "rag" else "inputs"
    if RUN_MARKERS.intersection(parts[:-1]) or relative.name in RUN_RECORDS:
        return "runs"
    if relative.suffix.lower() in {".md", ".pdf"}:
        return "reports"
    return "results"


def _allowed(relative: PurePosixPath) -> bool:
    return (
        not relative.is_absolute()
        and len(relative.parts) >= 2
        and relative.parts[0] in ROOT_FOLDERS
        and relative.suffix.lower() in FORMATS
        and all(
            not part.startswith(".") or part == ".rag_index.sqlite" and i == len(relative.parts) - 1
            for i, part in enumerate(relative.parts)
        )
    )


def _module(relative: PurePosixPath) -> str:
    group, module, *_ = relative.parts
    if group == "main_dashboard":
        return "main_dashboard"
    if group == "validated":
        return "legacy"
    return module if module in {"m1", "m2", "m3", "m4", "main_dashboard", "rag"} else "shared"


def _can_preview(relative: PurePosixPath) -> bool:
    return relative.suffix.lower() == ".csv" and "scraped_data" not in relative.parts


def inventory() -> dict:
    base = DATA_ROOT.resolve()
    if not base.is_dir():
        raise FileNotFoundError("The project data folder is not available.")
    items = []
    for folder in ROOT_FOLDERS:
        start = base / folder
        if start.resolve() != start or not start.is_dir():
            continue
        for directory, folders, filenames in os.walk(start, followlinks=False):
            parent = Path(directory)
            folders[:] = [
                name for name in folders
                if not name.startswith(".") and (parent / name).resolve() == parent / name
            ]
            for name in filenames:
                path = parent / name
                relative = PurePosixPath(path.relative_to(base).as_posix())
                if not _allowed(relative) or path.resolve() != path:
                    continue
                try:
                    stat = path.stat()
                except FileNotFoundError:  # File removed by a model run during the scan.
                    continue
                if not file_stat.S_ISREG(stat.st_mode):
                    continue
                items.append({
                    "path": relative.as_posix(),
                    "name": relative.name,
                    "category": _category(relative),
                    "module": _module(relative),
                    "format": relative.suffix[1:].upper(),
                    "bytes": stat.st_size,
                    "modified_at": datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat(),
                    "sample": folder == "validated" or any(SAMPLE_MARKER.search(part.lower()) for part in relative.parts),
                    "preview": _can_preview(relative),
                })
    return {"items": sorted(items, key=lambda item: item["path"].casefold())}


def preview_csv(path: str) -> dict:
    relative = PurePosixPath(path)
    if "\\" in path or ":" in path or not _allowed(relative) or not _can_preview(relative):
        raise FileNotFoundError("CSV preview is unavailable for this file.")
    base = DATA_ROOT.resolve()
    target = base.joinpath(*relative.parts)
    if target.resolve() != target or not target.is_file():
        raise FileNotFoundError("CSV preview is unavailable for this file.")

    with target.open("rb") as stream:
        data = stream.read(PREVIEW_BYTES + 1)
    limited = len(data) > PREVIEW_BYTES
    text = data[:PREVIEW_BYTES].decode("utf-8-sig", errors="replace")
    if limited:
        text = text.rpartition("\n")[0] + "\n"
    try:
        dialect = csv.Sniffer().sniff(text[:8192], delimiters=",;\t")
    except csv.Error:
        dialect = csv.excel
    reader = csv.reader(io.StringIO(text, newline=""), dialect, strict=True)
    columns = next(reader, [])
    rows = []
    try:
        for row in reader:
            if not any(row):
                continue
            if len(rows) == PREVIEW_ROWS:
                limited = True
                break
            rows.append([value[:300] for value in row[:PREVIEW_COLUMNS]])
    except csv.Error:
        if not limited:
            raise
    return {
        "columns": [column[:300] for column in columns[:PREVIEW_COLUMNS]],
        "rows": rows,
        "limited": limited or len(columns) > PREVIEW_COLUMNS,
    }
