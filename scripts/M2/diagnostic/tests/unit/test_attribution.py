import numpy as np
import pandas as pd

from src.event_analysis.attribution import (build_driver_table, class_level_tests, holm,
                                            permutation_test, seasonal_z, trailing_surge_z)


def test_seasonal_z_is_calendar_matched():
    idx = pd.date_range("2010-01-01", periods=48, freq="MS")
    s = pd.Series(np.where(idx.month == 7, 30.0, 10.0) + np.tile([0, 1, 0, -1], 12)[:48] * 0.1, index=idx)
    z = seasonal_z(s)
    assert abs(z.mean()) < 1e-9 and z.abs().max() < 2.5   # July is not 'extreme' vs other Julys


def test_trailing_surge_uses_only_the_past():
    s = pd.Series([10.0] * 24 + [100.0] + [10.0] * 3, index=pd.date_range("2015-01-01", periods=28, freq="MS"))
    z = trailing_surge_z(s)
    assert z.iloc[24] > 10                      # spike detected against past
    assert z.iloc[25] < 2                       # spike does not leak backwards/forwards wrongly
    assert z.iloc[:12].isna().all()             # needs 12 months of history


def test_permutation_detects_planted_signal_and_not_noise():
    rng = np.random.default_rng(0)
    idx = pd.date_range("2008-01-01", periods=200, freq="MS")
    d = pd.DataFrame({"weather_stress_z": rng.normal(size=200), "oil_yoy_abs_z": rng.normal(size=200).__abs__(),
                      "conflict_surge_z": rng.normal(size=200)}, index=idx)
    flagged = idx[[10, 35, 60, 85, 110, 135, 160, 185]]
    d.loc[flagged, "weather_stress_z"] = 3.0
    f = pd.DataFrame({"month": flagged, "sign": 1.0})
    hit = permutation_test(d, f, idx, "weather_stress_z", n_perm=500)
    miss = permutation_test(d, f, idx, "conflict_surge_z", n_perm=500)
    assert hit["p_value"] < 0.01 and miss["p_value"] > 0.05


def test_too_few_flagged_months_is_reported_not_guessed():
    idx = pd.date_range("2008-01-01", periods=50, freq="MS")
    d = pd.DataFrame({"weather_stress_z": 0.0, "oil_yoy_abs_z": 0.0, "conflict_surge_z": 0.0}, index=idx)
    r = permutation_test(d, pd.DataFrame({"month": idx[:3], "sign": 1.0}), idx, "weather_stress_z", n_perm=50)
    assert r["status"] == "INSUFFICIENT_DATA"


def test_holm_monotone_and_capped():
    adj = holm([0.01, 0.04, 0.03])
    assert adj[0] == 0.03 and adj[2] == 0.06 and adj[1] == 0.06
    assert all(a <= 1 for a in holm([0.9, 0.8]))
