"""
IMF Data API (DataMapper) acquisition module.

Purpose: fetch IMF macroeconomic indicators for Tunisia (see
configs/sources.yaml entry 'imf_sdmx').

API docs: https://www.imf.org/external/datamapper/api/help
No authentication required. Note: despite the source registry name
("imf_sdmx"), the DataMapper API used here is a simpler REST/JSON API, not
full SDMX — it is sufficient for the annual country-indicator series this
project needs and avoids a much heavier SDMX client dependency.

Status: IMPLEMENTED. Makes real HTTP GET requests when called.
"""
from __future__ import annotations

from typing import Any

import requests

from ..result import AcquisitionResult, AcquisitionStatus
from ...fetch.snapshot import SnapshotWriter

BASE_URL = "https://www.imf.org/external/datamapper/api/v1/{indicator}/{country}"

# Curated subset relevant to this project's economic dimensions.
INDICATOR_CODES = {
    "gdp_current_usd": "NGDPD",
    "gdp_growth_annual_pct": "NGDP_RPCH",
    "inflation_avg_cpi_pct": "PCPIPCH",
    "current_account_balance_pct_gdp": "BCA_NGDPD",
    "general_gov_debt_pct_gdp": "GGXWDG_NGDP",
}


def fetch_imf(
    indicator: str,
    country: str = "TUN",
    raw_snapshot_dir: str | None = None,
    session: requests.Session | None = None,
) -> AcquisitionResult:
    """Fetch one IMF DataMapper indicator series for `country` (ISO3,
    default Tunisia).

    `indicator` may be a known key from INDICATOR_CODES or a raw IMF
    DataMapper indicator code (e.g. "NGDPD").

    Returns one record per year: {"indicator_code", "country", "date",
    "value"}. IMF DataMapper omits years with no data entirely (it does not
    return nulls) — this is preserved as-is; TEI does not backfill gaps.
    """
    source_id = "imf_sdmx"
    indicator_code = INDICATOR_CODES.get(indicator, indicator)
    url = BASE_URL.format(indicator=indicator_code, country=country)

    sess = session or requests
    try:
        response = sess.get(url, timeout=30)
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

    values_block = payload.get("values", {}).get(indicator_code, {}).get(country)
    if not values_block:
        return AcquisitionResult(
            source_id=source_id,
            status=AcquisitionStatus.UNAVAILABLE,
            warnings=[f"No data returned for indicator {indicator_code}, country {country}"],
            raw_snapshot_paths=raw_snapshot_paths,
        )

    records: list[dict[str, Any]] = [
        {
            "indicator_code": indicator_code,
            "country": country,
            "date": year,
            "value": value,
            "source": "imf_sdmx",
        }
        for year, value in sorted(values_block.items())
    ]

    return AcquisitionResult(
        source_id=source_id,
        status=AcquisitionStatus.SUCCESS,
        records=records,
        raw_snapshot_paths=raw_snapshot_paths,
    )
