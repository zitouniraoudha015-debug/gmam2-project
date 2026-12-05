from unittest.mock import MagicMock
import numpy as np, pandas as pd
from src.acquisition.climate.open_meteo import fetch_open_meteo_historical
from src.acquisition.climate.nasa_power import fetch_nasa_power_daily
from src.feature_engineering.climate_indices import monthly_by_location, national_index
from src.event_analysis.anomaly_windows import build_episodes, build_windows, summarize_index


def _r(code, body):
    r = MagicMock(); r.status_code = code; r.text = str(body); r.json.return_value = body; return r


def test_open_meteo_parse_and_retry():
    body = {"daily": {"time": ["2020-01-01", "2020-01-02"], "temperature_2m_mean": [10.0, None],
            "temperature_2m_max": [15, 16], "temperature_2m_min": [5, 6], "precipitation_sum": [0, 1.2]}}
    s = MagicMock(); s.get.side_effect = [_r(429, {}), _r(200, body)]
    res = fetch_open_meteo_historical(36.8, 10.2, "2020-01-01", "2020-01-02", "Tunis", session=s, sleep=lambda x: None)
    assert res.status.value == "SUCCESS" and len(res.records) == 2
    assert res.records[1]["temperature_2m_mean"] is None and s.get.call_count == 2


def test_nasa_missing_is_null():
    par = {"T2M": {"20200101": 11.0, "20200102": -999}, "T2M_MAX": {"20200101": 15, "20200102": -999},
           "T2M_MIN": {"20200101": 7, "20200102": -999}, "PRECTOTCORR": {"20200101": 0, "20200102": -999}}
    s = MagicMock(); s.get.return_value = _r(200, {"properties": {"parameter": par}})
    res = fetch_nasa_power_daily(36.8, 10.2, "2020-01-01", "2020-01-02", session=s)
    assert res.records[1]["temperature_2m_mean"] is None and res.records[0]["date"] == "2020-01-01"


def test_cdd_hdd_and_anomaly():
    days = pd.date_range("1991-01-01", "2023-12-31")
    t = 18 + 10 * np.sin((days.dayofyear - 110) / 365 * 2 * np.pi)
    t = t + np.where((days.year == 2023) & (days.month == 7), 6, 0)   # hot July 2023
    d = pd.DataFrame({"date": days, "location": "Tunis", "temperature_2m_mean": t,
                      "temperature_2m_max": t + 5, "temperature_2m_min": t - 5, "precipitation_sum": 0.0})
    n = national_index(monthly_by_location(d), weights={"Tunis": 1.0})
    jul = n[n.month == "2023-07-01"].iloc[0]
    assert jul.temp_mean_z > 3 and jul.cdd > 0 and jul.hdd == 0


def test_episodes_windows_and_summary():
    a = pd.DataFrame({"type_serie": ["consommation"] * 3 + ["production"],
                      "month": pd.to_datetime(["2020-07-01", "2020-08-01", "2021-07-01", "2020-08-01"]),
                      "final_status": ["anomalie_candidate"] * 4, "priority_level": [3, 2, 3, 1],
                      "direction_value": [-5.0, -6.0, -9.0, 3.0],
                      "direction": ["below_expected"] * 3 + ["above_expected"]})
    ep = build_episodes(a)
    assert len(ep) == 3 and ep.iloc[0].n_anomalous_months == 2 and ep.iloc[0].best_priority == 2
    assert "PROD-2020-08" in ep[ep.episode_id == "CONS-2020-07"].overlaps_with.iloc[0]
    w = build_windows(ep, a)
    c = w[w.episode_id == "CONS-2020-07"]
    assert list(c.phase) == ["lead_-2", "lead_-1", "anomaly", "anomaly"]
    idx = pd.DataFrame({"month": pd.date_range("2019-01-01", "2022-12-01", freq="MS")}); idx["x"] = 1.0
    s = summarize_index(w, idx, ["x"], "c_")
    assert "c_x_lead" in s.columns and "c_coverage" in s.columns


def test_open_meteo_429_waits_a_minute_and_paces_chunks():
    from src.acquisition.climate.open_meteo import fetch_open_meteo_historical as f
    body = {"daily": {"time": ["2000-01-01"], "temperature_2m_mean": [10.0], "temperature_2m_max": [12],
                      "temperature_2m_min": [8], "precipitation_sum": [0]}}
    s = MagicMock(); s.get.side_effect = [_r(429, {}), _r(200, body), _r(200, body)]
    waits = []
    res = f(36.8, 10.2, "2000-01-01", "2010-12-31", session=s, sleep=waits.append)   # 2 chunks
    assert res.status.value == "SUCCESS" and 65 in waits and 13.0 in waits


def test_retry_only_on_transient():
    from src.fetch.retry import retry_acquisition
    from src.acquisition.result import AcquisitionResult
    calls = []
    def flaky():
        calls.append(1)
        return AcquisitionResult.failed("x", "Request error: Read timed out") if len(calls) < 2 else \
            AcquisitionResult("x", __import__("src.acquisition.result", fromlist=["AcquisitionStatus"]).AcquisitionStatus.SUCCESS)
    assert retry_acquisition(flaky, sleep=lambda s: None).status.value == "SUCCESS" and len(calls) == 2
    n = []
    def perm():
        n.append(1); return AcquisitionResult.failed("x", "HTTP 404: nope")
    retry_acquisition(perm, sleep=lambda s: None); assert len(n) == 1
