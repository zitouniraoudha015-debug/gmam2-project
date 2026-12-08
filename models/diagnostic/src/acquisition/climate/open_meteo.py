"""
Open-Meteo Historical Weather API (ERA5-based reanalysis, free, no key).

Docs: https://open-meteo.com/en/docs/historical-weather-api
Endpoint: https://archive-api.open-meteo.com/v1/archive
Fetches DAILY temperature (mean/max/min) and precipitation for one point,
in decade-sized chunks with retry/backoff on 429/5xx.

Status: IMPLEMENTED (tested with simulated HTTP responses; run scripts/build_climate_indices.py
for the live check).
"""
from __future__ import annotations

import time
from datetime import date

import requests

from ..result import AcquisitionResult, AcquisitionStatus

URL = "https://archive-api.open-meteo.com/v1/archive"
DAILY_VARS = ["temperature_2m_mean", "temperature_2m_max", "temperature_2m_min", "precipitation_sum"]


def _chunks(start: date, end: date, years: int = 10):
    s = start
    while s <= end:
        e = min(date(s.year + years - 1, 12, 31), end)
        yield s, e
        s = date(e.year + 1, 1, 1)


def fetch_open_meteo_historical(latitude: float, longitude: float, start: str, end: str,
                                location: str = "", session=None, max_retries: int = 5,
                                sleep=time.sleep, pause_between_chunks: float = 13.0) -> AcquisitionResult:
    sid = "open_meteo_historical"
    sess = session or requests
    records, warnings = [], []
    # Open-Meteo weights a request by (days x variables): a 10-year, 4-variable chunk
    # costs ~100 of the 600/minute budget, so chunks are paced and a 429 waits out
    # the full minute before retrying.
    first = True
    for s, e in _chunks(date.fromisoformat(start), date.fromisoformat(end)):
        if not first:
            sleep(pause_between_chunks)
        first = False
        params = {"latitude": latitude, "longitude": longitude, "start_date": s.isoformat(),
                  "end_date": e.isoformat(), "daily": ",".join(DAILY_VARS),
                  "timezone": "Africa/Tunis"}
        resp = None
        for attempt in range(max_retries):
            try:
                resp = sess.get(URL, params=params, timeout=60)
            except requests.RequestException as exc:
                if attempt == max_retries - 1:
                    return AcquisitionResult.failed(sid, f"Request error: {exc}")
                sleep(2 ** attempt); continue
            if resp.status_code in (429, 500, 502, 503, 504) and attempt < max_retries - 1:
                sleep(65 if resp.status_code == 429 else 5 * 2 ** attempt); continue
            break
        if resp.status_code != 200:
            return AcquisitionResult.failed(sid, f"HTTP {resp.status_code}: {resp.text[:300]}")
        try:
            daily = resp.json()["daily"]
            days = daily["time"]
        except (ValueError, KeyError) as exc:
            return AcquisitionResult.failed(sid, f"Unexpected response shape: {exc}")
        for i, d in enumerate(days):
            rec = {"date": d, "location": location, "latitude": latitude,
                   "longitude": longitude, "source": sid}
            for v in DAILY_VARS:
                rec[v] = (daily.get(v) or [None] * len(days))[i]
            records.append(rec)
    if not records:
        return AcquisitionResult(sid, AcquisitionStatus.UNAVAILABLE, warnings=["No rows returned."])
    nulls = sum(r["temperature_2m_mean"] is None for r in records)
    if nulls:
        warnings.append(f"{nulls}/{len(records)} days have null mean temperature (kept as null, not imputed).")
    return AcquisitionResult(sid, AcquisitionStatus.PARTIAL if nulls == len(records) else AcquisitionStatus.SUCCESS,
                             records=records, warnings=warnings)
