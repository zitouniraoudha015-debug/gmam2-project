"""
World Bank API acquisition module.

Purpose: fetch World Bank indicators for Tunisia (see configs/sources.yaml
entry 'world_bank_api'). Cross-checks against existing data/dhia/worldbank
exports are a manual/analytical step (see docs/existing_data_inventory.md);
this module does not deduplicate automatically, it only fetches and snapshots.

API docs: https://datahelpdesk.worldbank.org/knowledgebase/articles/889392
No authentication required.

Status: IMPLEMENTED. Makes real HTTP GET requests when called.
"""
from __future__ import annotations

from typing import Any

import requests

from ..result import AcquisitionResult, AcquisitionStatus
from ...fetch.snapshot import SnapshotWriter

BASE_URL = "https://api.worldbank.org/v2/country/{country}/indicator/{indicator}"

# A small curated set matching the spec's "expected indicators" for the
# economic activity / household pressure dimensions. Callers may pass any
# other valid World Bank indicator code via `indicator`.
INDICATOR_CODES = {
    "gdp_current_usd": "NY.GDP.MKTP.CD",
    "gdp_per_capita": "NY.GDP.PCAP.CD",
    "gdp_growth_annual_pct": "NY.GDP.MKTP.KD.ZG",
    "inflation_cpi_annual_pct": "FP.CPI.TOTL.ZG",
    "population_total": "SP.POP.TOTL",
    "energy_use_per_capita": "EG.USE.PCAP.KG.OE",
    "unemployment_pct": "SL.UEM.TOTL.ZS",
}


def fetch_world_bank(
    indicator: str,
    country: str = "TN",
    start_year: int = 2011,
    end_year: int | None = None,
    raw_snapshot_dir: str | None = None,
    session: requests.Session | None = None,
) -> AcquisitionResult:
    """Fetch one World Bank indicator time series for `country` (ISO2,
    default Tunisia).

    `indicator` may be a known key from INDICATOR_CODES or a raw World Bank
    indicator code (e.g. "NY.GDP.MKTP.CD").

    Returns an AcquisitionResult with one record per (year) observation:
    {"indicator_code", "country", "date", "value", "unit_note"}.
    Never fabricates missing years — World Bank returns null `value` for
    gaps, which is preserved as-is (value=None) rather than imputed.
    """
    source_id = "world_bank_api"
    indicator_code = INDICATOR_CODES.get(indicator, indicator)
    end_year = end_year or 9999  # World Bank clamps to its own latest year
    url = BASE_URL.format(country=country, indicator=indicator_code)
    params = {
        "format": "json",
        "date": f"{start_year}:{end_year}",
        "per_page": 1000,
    }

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
            pass  # a snapshot for this exact second already exists; non-fatal

    try:
        payload = response.json()
    except ValueError as exc:
        return AcquisitionResult.failed(source_id, f"Invalid JSON response: {exc}")

    if not isinstance(payload, list) or len(payload) < 2:
        return AcquisitionResult(
            source_id=source_id,
            status=AcquisitionStatus.UNAVAILABLE,
            warnings=[f"Unexpected World Bank response shape: {payload}"],
            raw_snapshot_paths=raw_snapshot_paths,
        )

    meta_block, data_block = payload[0], payload[1]
    if data_block is None:
        return AcquisitionResult(
            source_id=source_id,
            status=AcquisitionStatus.UNAVAILABLE,
            warnings=[f"No data returned for indicator {indicator_code}, country {country}"],
            raw_snapshot_paths=raw_snapshot_paths,
        )

    records: list[dict[str, Any]] = []
    null_count = 0
    for entry in data_block:
        value = entry.get("value")
        if value is None:
            null_count += 1
        records.append(
            {
                "indicator_code": indicator_code,
                "indicator_name": entry.get("indicator", {}).get("value"),
                "country": entry.get("country", {}).get("value", country),
                "country_iso": entry.get("countryiso3code"),
                "date": entry.get("date"),
                "value": value,
                "source": "world_bank_api",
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

