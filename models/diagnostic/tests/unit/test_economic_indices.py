import numpy as np, pandas as pd
from src.feature_engineering.economic_indices import to_monthly, market_index, annual_table, attach_annual


def test_monthly_from_daily_strings_and_nulls():
    recs = [{"date": "2020-01-01", "value": "50"}, {"date": "2020-01-02", "value": "60"},
            {"date": "2020-02-03", "value": None}, {"date": "2020-03-01", "value": "."}]
    s = to_monthly(recs)
    assert s["2020-01-01"] == 55 and np.isnan(s["2020-02-01"])


def test_market_yoy():
    s = pd.Series(np.arange(1, 25) * 10.0, index=pd.date_range("2019-01-01", periods=24, freq="MS"))
    m = market_index({"brent": s})
    assert abs(m.loc[12, "brent_yoy_pct"] - 1200.0) < 1e-9 and np.isnan(m.loc[5, "brent_yoy_pct"])


def test_annual_projection_flag_and_attach_no_ffill():
    recs = {"gdp": [{"date": "2022", "value": 2.0}, {"date": "2023", "value": 0.4}, {"date": "2026", "value": 2.1}]}
    a = annual_table(recs, current_year=2026)
    assert bool(a.loc[a.year == 2026, "is_projection"].iloc[0]) and not a.loc[a.year == 2023, "is_projection"].iloc[0]
    ep = pd.DataFrame({"episode_id": ["E1", "E2"], "start": pd.to_datetime(["2023-02-01", "2024-02-01"]),
                       "window_start": pd.to_datetime(["2022-12-01", "2023-12-01"])})
    c = attach_annual(ep, a)
    assert c.loc[0, "macro_gdp_start_year"] == 0.4 and c.loc[0, "macro_gdp_window_year"] == 2.0
    assert np.isnan(c.loc[1, "macro_gdp_start_year"]) and c.loc[1, "macro_has_missing"]   # 2024 NOT filled


def test_monthly_accepts_pink_sheet_and_eia_date_formats():
    s = to_monthly([{"date": "1960M01", "value": 10}, {"date": "1960M01", "value": 20}, {"date": "1960M03", "value": 40}])
    assert s["1960-01-01"] == 15 and np.isnan(s["1960-02-01"]) and s["1960-03-01"] == 40
    assert to_monthly([{"date": "2020-05", "value": "7"}])["2020-05-01"] == 7
    import pytest
    with pytest.raises(ValueError):
        to_monthly([{"date": "garbage", "value": 1}])