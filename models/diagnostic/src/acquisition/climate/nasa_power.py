"""
NASA POWER daily point API (free, no key) -- independent second climate source
used to cross-check Open-Meteo.

Docs: https://power.larc.nasa.gov/docs/services/api/temporal/daily/
Response: properties.parameter.<VAR> = {"YYYYMMDD": value}; -999 = missing.

Status: IMPLEMENTED (tested with simulated HTTP responses; live check pending).
"""
from __future__ import annotations

import time

import requests

from ..result import AcquisitionResult, AcquisitionStatus

URL = "https://power.larc.nasa.gov/api/temporal/daily/point"
PARAMS = {"T2M": "temperature_2m_mean", "T2M_MAX": "temperature_2m_max",
          "T2M_MIN": "temperature_2m_min", "PRECTOTCORR": "precipitation_sum"}
MISSING = -999.0


def fetch_nasa_power_daily(latitude: float, longitude: float, start: str, end: str,
                           location: str = "", session=None, max_retries: int = 4,
                           sleep=time.sleep) -> AcquisitionResult:
    sid = "nasa_power"
    sess = session or requests
    q = {"parameters": ",".join(PARAMS), "community": "RE", "longitude": longitude,
         "latitude": latitude, "start": start.replace("-", ""), "end": end.replace("-", ""),
         "format": "JSON"}
    resp = None
    for attempt in range(max_retries):
        try:
            resp = sess.get(URL, params=q, timeout=120)
        except requests.RequestException as exc:
            if attempt == max_retries - 1:
                return AcquisitionResult.failed(sid, f"Request error: {exc}")
            sleep(2 ** attempt); continue
        if resp.status_code in (429, 500, 502, 503, 504) and attempt < max_retries - 1:
            sleep(5 * 2 ** attempt); continue
        break
    if resp.status_code != 200:
        return AcquisitionResult.failed(sid, f"HTTP {resp.status_code}: {resp.text[:300]}")
    try:
        par = resp.json()["properties"]["parameter"]
        days = sorted(par["T2M"])
    except (ValueError, KeyError) as exc:
        return AcquisitionResult.failed(sid, f"Unexpected response shape: {exc}")
    records, nulls = [], 0
    for d in days:
        rec = {"date": f"{d[:4]}-{d[4:6]}-{d[6:]}", "location": location, "latitude": latitude,
               "longitude": longitude, "source": sid}
        for k, name in PARAMS.items():
            v = par.get(k, {}).get(d)
            rec[name] = None if v is None or float(v) == MISSING else float(v)
        nulls += rec["temperature_2m_mean"] is None
        records.append(rec)
    warnings = [f"{nulls}/{len(records)} days missing mean temperature (-999 -> null)."] if nulls else []
    return AcquisitionResult(sid, AcquisitionStatus.SUCCESS if records else AcquisitionStatus.UNAVAILABLE,
                             records=records, warnings=warnings)
