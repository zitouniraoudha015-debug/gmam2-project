"""
FRED acquisition module.

Purpose: fetch global benchmark macro/financial series (see
configs/sources.yaml entry 'fred'). Requires FRED_API_KEY.

API docs: https://fred.stlouisfed.org/docs/api/fred/series_observations.html

Status: IMPLEMENTED. Makes real HTTP GET requests when called.
"""
from __future__ import annotations

import os
from typing import Any

import requests

from ..result import AcquisitionResult, AcquisitionStatus
from ...fetch.snapshot import SnapshotWriter

BASE_URL = "https://api.stlouisfed.org/fred/series/observations"


def fetch_fred(
    series_id: str,
    api_key: str | None = None,
    start_date: str = "2011-01-01",
    end_date: str | None = None,
    raw_snapshot_dir: str | None = None,
    session: requests.Session | None = None,
) -> AcquisitionResult:
    """Fetch one FRED series' observations.

    `series_id` examples relevant to this spec: "DCOILWTICO" (WTI crude),
    "DCOILBRENTEU" (Brent crude), "POILAPSPINDEXM" (IMF oil price index).

    Returns UNAVAILABLE (not FAILED) if FRED_API_KEY is missing, since this
    is a configuration gap, not a network/API failure.
    """
    source_id = "fred"
    key = api_key or os.environ.get("FRED_API_KEY", "").strip()
    if not key:
        return AcquisitionResult.unavailable(
            source_id, "FRED_API_KEY is not set in the environment."
        )

    params = {
        "series_id": series_id,
        "api_key": key,
        "file_type": "json",
        "observation_start": start_date,
    }
    if end_date:
        params["observation_end"] = end_date

    sess = session or requests
    try:
        response = sess.get(BASE_URL, params=params, timeout=30)
    except requests.RequestException as exc:
        return AcquisitionResult.failed(source_id, f"Request error: {exc}")

    if response.status_code != 200:
        return AcquisitionResult.failed(
            source_id, f"HTTP {response.status_code}: {response.text[:300]}"
        )

    raw_snapshot_paths: list[str] = []
    if raw_snapshot_dir:
        try:
            meta = SnapshotWriter(raw_snapshot_dir).write(
                url=response.url,
                content=response.content,
                fetch_status="OK",
                content_type=response.headers.get("Content-Type"),
                http_status_code=response.status_code,
                file_extension=".json",
            )
            raw_snapshot_paths.append(str(meta.content_sha256))
        except FileExistsError:
            pass

    try:
        payload = response.json()
    except ValueError as exc:
        return AcquisitionResult.failed(source_id, f"Invalid JSON response: {exc}")

    observations = payload.get("observations")
    if observations is None:
        return AcquisitionResult(
            source_id=source_id,
            status=AcquisitionStatus.UNAVAILABLE,
            warnings=[f"Unexpected FRED response shape: {list(payload.keys())}"],
            raw_snapshot_paths=raw_snapshot_paths,
        )

    records: list[dict[str, Any]] = []
    null_count = 0
    for obs in observations:
        raw_value = obs.get("value")
        # FRED encodes missing observations as the literal string "."
        value: float | None
        if raw_value in (None, "."):
            value = None
            null_count += 1
        else:
            try:
                value = float(raw_value)
            except ValueError:
                value = None
                null_count += 1
        records.append(
            {
                "series_id": series_id,
                "date": obs.get("date"),
                "value": value,
                "source": "fred",
            }
        )

    warnings = []
    status = AcquisitionStatus.SUCCESS
    if records and null_count == len(records):
        status = AcquisitionStatus.PARTIAL
        warnings.append("All returned observations have null value.")
    elif null_count > 0:
        warnings.append(f"{null_count}/{len(records)} observations have null value.")

    return AcquisitionResult(
        source_id=source_id,
        status=status,
        records=records,
        warnings=warnings,
        raw_snapshot_paths=raw_snapshot_paths,
    )
