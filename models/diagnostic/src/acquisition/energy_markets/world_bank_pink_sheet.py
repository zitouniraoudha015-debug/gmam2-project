"""
World Bank Commodity Markets (Pink Sheet) acquisition module.

Purpose: download and parse the monthly Pink Sheet XLSX workbook (see
configs/sources.yaml entry 'world_bank_pink_sheet'). The Pink Sheet is
published at a URL that changes with each monthly update
(https://www.worldbank.org/en/research/commodity-markets), so callers must
supply the current direct download URL rather than relying on a hardcoded
link here (the current URL is PLANNED/TO_VERIFY per the source registry —
operators should check the World Bank commodity-markets page for the
current CMO-Pink-Sheet-*.xlsx link before each run).

Workbook structure (as of documented Pink Sheet releases): a "Monthly
Prices" sheet with commodities as columns and monthly dates as rows,
starting a few rows down after a title block. This parser is defensive:
it looks for the header row by scanning for a date-like first column
rather than assuming a fixed row number, since the exact row has shifted
across Pink Sheet vintages.

Status: IMPLEMENTED (parsing logic). `fetch_pink_sheet()` downloads +
parses; `parse_pink_sheet_workbook()` parses pre-downloaded bytes directly
for testability without network access.
"""
from __future__ import annotations

from datetime import datetime
from io import BytesIO
from typing import Any

import requests

from ..result import AcquisitionResult, AcquisitionStatus
from ...fetch.snapshot import SnapshotWriter

# Commodities this project cares about (oil/gas/coal per the spec); the
# actual Pink Sheet column header text varies slightly by vintage, so this
# is a set of case-insensitive substrings to match against column headers.
RELEVANT_COMMODITY_PATTERNS = {
    "crude_oil_average": "crude oil, average",
    "crude_oil_brent": "crude oil, brent",
    "crude_oil_wti": "crude oil, wti",
    "natural_gas_us": "natural gas, us",
    "natural_gas_europe": "natural gas, europe",
    "coal_australian": "coal, australian",
}


def parse_pink_sheet_workbook(
    content: bytes, sheet_name: str = "Monthly Prices"
) -> AcquisitionResult:
    """Parse a Pink Sheet XLSX workbook's bytes into long-format records:
    one record per (commodity, month): {"commodity", "date", "value",
    "source"}.

    Never fabricates data: if the expected sheet/header structure is not
    found, returns UNAVAILABLE with a clear warning rather than guessing.
    """
    source_id = "world_bank_pink_sheet"
    try:
        import openpyxl
    except ImportError as exc:
        return AcquisitionResult.failed(
            source_id,
            "openpyxl is not installed. Install it with: pip install "
            "openpyxl (see TEI/requirements.txt).",
        )

    try:
        workbook = openpyxl.load_workbook(BytesIO(content), data_only=True, read_only=True)
    except Exception as exc:  # noqa: BLE001 - openpyxl raises various error types
        return AcquisitionResult.failed(source_id, f"Failed to open workbook: {exc}")

    if sheet_name not in workbook.sheetnames:
        return AcquisitionResult(
            source_id=source_id,
            status=AcquisitionStatus.UNAVAILABLE,
            warnings=[
                f"Sheet '{sheet_name}' not found. Available sheets: "
                f"{workbook.sheetnames}"
            ],
        )

    sheet = workbook[sheet_name]
    rows = list(sheet.iter_rows(values_only=True))

    header_row_idx = None
    for i, row in enumerate(rows):
        if not row:
            continue
        joined = " ".join(str(c) for c in row if c).lower()
        if "crude" in joined:
            header_row_idx = i
            break

    if header_row_idx is None:
        return AcquisitionResult(
            source_id=source_id,
            status=AcquisitionStatus.UNAVAILABLE,
            warnings=["Could not locate a header row containing commodity names."],
        )

    header_row = rows[header_row_idx]
    column_indices: dict[str, int] = {}
    for key, pattern in RELEVANT_COMMODITY_PATTERNS.items():
        for col_idx, header_value in enumerate(header_row):
            if header_value and pattern in str(header_value).lower():
                column_indices[key] = col_idx
                break

    if not column_indices:
        return AcquisitionResult(
            source_id=source_id,
            status=AcquisitionStatus.UNAVAILABLE,
            warnings=["None of the expected commodity columns were found in the header row."],
        )

    records: list[dict[str, Any]] = []
    for row in rows[header_row_idx + 1 :]:
        if not row or row[0] is None:
            continue
        date_value = row[0]
        if isinstance(date_value, datetime):
            date_str = date_value.strftime("%Y-%m")
        else:
            date_str = str(date_value)

        for commodity_key, col_idx in column_indices.items():
            if col_idx >= len(row):
                continue
            value = row[col_idx]
            records.append(
                {
                    "commodity": commodity_key,
                    "date": date_str,
                    "value": float(value) if isinstance(value, (int, float)) else None,
                    "source": "world_bank_pink_sheet",
                }
            )

    null_count = sum(1 for r in records if r["value"] is None)
    warnings = []
    status = AcquisitionStatus.SUCCESS
    if records and null_count == len(records):
        status = AcquisitionStatus.PARTIAL
        warnings.append("All parsed observations have null value.")

    return AcquisitionResult(
        source_id=source_id,
        status=status,
        records=records,
        warnings=warnings,
    )


def fetch_pink_sheet(
    url: str,
    sheet_name: str = "Monthly Prices",
    raw_snapshot_dir: str | None = None,
    session: requests.Session | None = None,
) -> AcquisitionResult:
    """Download the Pink Sheet XLSX from `url` and parse it.

    `url` must be the current direct download link for the workbook (see
    module docstring — the World Bank changes this URL every release).
    """
    source_id = "world_bank_pink_sheet"
    sess = session or requests
    try:
        response = sess.get(url, timeout=60)
    except requests.RequestException as exc:
        return AcquisitionResult.failed(source_id, f"Request error: {exc}")

    if response.status_code != 200:
        return AcquisitionResult.failed(
            source_id, f"HTTP {response.status_code} downloading Pink Sheet"
        )

    if raw_snapshot_dir:
        try:
            SnapshotWriter(raw_snapshot_dir).write(
                url=url,
                content=response.content,
                fetch_status="OK",
                content_type=response.headers.get("Content-Type"),
                http_status_code=response.status_code,
                file_extension=".xlsx",
            )
        except FileExistsError:
            pass

    return parse_pink_sheet_workbook(response.content, sheet_name=sheet_name)
