import numpy as np
import pandas as pd

from src.event_analysis.episode_report import geopolitics_detail, tag_text


def test_tags_multilingual():
    assert "electricity_outage" in tag_text("Coupure de courant massive à Sfax")
    assert "unrest_strike" in tag_text("إضراب عام في قفصة")
    assert tag_text("Football results") == []


def test_geopolitics_unavailable_before_2013_and_baseline_computed():
    idx = pd.date_range("2013-01-01", periods=40, freq="MS")
    raw = pd.DataFrame({"month": idx, "events": 10, "fatalities": 0, "event_type": "Protests", "admin1": "Tunis"})
    acled = pd.DataFrame({"month": idx, "events": 10})
    assert geopolitics_detail(raw, acled, pd.DatetimeIndex(["2012-05-01"]))["available"] is False
    g = geopolitics_detail(raw, acled, idx[30:33])
    assert g["events"] == 30 and g["baseline_monthly_events"] == 10 and not np.isnan(g["window_monthly_events"])
