"""
EIA Open Data API acquisition module.

Purpose: fetch international oil/gas/electricity price and production
series (see configs/sources.yaml entry 'eia_open_data'). Requires
EIA_API_KEY. Cross-check against the existing raw extract at
data/salim/nearby_countries_scraped_raw/data/eia_international_raw.csv
before re-fetching (manual/analytical step, not automated here).

API docs: https://www.eia.gov/opendata/documentation.php (v2 API)

Status: IMPLEMENTED. Makes real HTTP GET requests when called.
"""
from __future__ import annotations

import os
from typing import Any

import requests

from ..result import AcquisitionResult, AcquisitionStatus
from ...fetch.snapshot import SnapshotWriter

BASE_URL = "https://api.eia.gov/v2/{route}/data/"


def fetch_eia(
    route: str,
    facets: dict[str, Any] | None = None,
    frequency: str = "monthly",
    data_columns: list[str] | None = None,
    start: str | None = None,
    end: str | None = None,
    api_key: str | None = None,
    raw_snapshot_dir: str | None = None,
    session: requests.Session | None = None,
) -> AcquisitionResult:
    """Fetch one EIA v2 API data route (e.g. "petroleum/pri/spt" for spot
    prices, "natural-gas/pri/fut" for futures, "electricity/..." variants).

    `route` must match an actual EIA v2 API route (see EIA's route browser
    at https://www.eia.gov/opendata/browser/). `facets` and `data_columns`
    are route-specific; callers must consult EIA documentation per route.

    Returns UNAVAILABLE (not FAILED) if EIA_API_KEY is missing.
    """
    source_id = "eia_open_data"
    key = api_key or os.environ.get("EIA_API_KEY", "").strip()
    if not key:
        return AcquisitionResult.unavailable(
            source_id, "EIA_API_KEY is not set in the environment."
        )

    url = BASE_URL.format(route=route)
    params: dict[str, Any] = {
        "api_key": key,
        "frequency": frequency,
        "data[0]": (data_columns or ["value"])[0],
    }
    if facets:
        for facet_key, facet_values in facets.items():
            values = facet_values if isinstance(facet_values, list) else [facet_values]
            for i, v in enumerate(values):
                params[f"facets[{facet_key}][{i}]"] = v
    if start:
        params["start"] = start
    if end:
        params["end"] = end

    sess = session or requests
    try:
        response = sess.get(url, params=params, timeout=30)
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

    response_block = payload.get("response", {})
    records_raw = response_block.get("data")
    if records_raw is None:
        return AcquisitionResult(
            source_id=source_id,
            status=AcquisitionStatus.UNAVAILABLE,
            warnings=[f"Unexpected EIA response shape: {list(payload.keys())}"],
            raw_snapshot_paths=raw_snapshot_paths,
        )

    records: list[dict[str, Any]] = [dict(r, source="eia_open_data") for r in records_raw]
    warnings = []
    status = AcquisitionStatus.SUCCESS
    if not records:
        status = AcquisitionStatus.PARTIAL
        warnings.append("EIA returned zero records for the given route/facets.")

    return AcquisitionResult(
        source_id=source_id,
        status=status,
        records=records,
        warnings=warnings,
        raw_snapshot_paths=raw_snapshot_paths,
    )
