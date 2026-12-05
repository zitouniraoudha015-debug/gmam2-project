"""Anomaly -> driver attribution (evidence aggregation, NOT causal inference).

Two complementary layers:

1. CLASS LEVEL  - do the flagged anomaly months, as a group, look unusual on a
   driver compared with ordinary months of the same calendar month?
   (calendar-matched permutation test, Holm-corrected within a series).
2. EPISODE LEVEL - for each anomaly episode, which drivers are "consistent
   with" it, which confounders overlap, and is news verification feasible?

Labels deliberately say "consistent_with_*" / "unexplained"; they never say
"caused_by". Every driver is seasonally matched (z vs the same calendar month),
because raw z-scores of CDD collapse in winter (sd ~ 0) and raw conflict counts
trend upward over time.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..feature_engineering.calendar_islamic import monthly_religious_calendar

WARM_MONTHS = {5, 6, 7, 8, 9, 10}
COVID_MONTHS = pd.date_range("2020-03-01", "2020-06-01", freq="MS")
SUPPORT_Z = 1.0          # |aligned z| at or above this counts as "consistent with"
MIN_TOPICAL_STORIES = 100  # per year, Media Cloud topical stories => news check feasible
SIGNED = {"weather_stress_z"}   # sign-aligned with anomaly direction
DRIVERS = ["weather_stress_z", "oil_yoy_abs_z", "gas_yoy_abs_z", "conflict_surge_z", "ramadan_eid_share"]
LABEL = {"weather_stress_z": "weather", "oil_yoy_abs_z": "oil_price", "gas_yoy_abs_z": "gas_price",
         "conflict_surge_z": "unrest", "ramadan_eid_share": "ramadan_eid"}
# a share of days (0..1) is not a z-score, so it needs its own "consistent with" threshold
SUPPORT = {"ramadan_eid_share": 0.5}


def support_threshold(col: str) -> float:
    return SUPPORT.get(col, SUPPORT_Z)


def seasonal_z(s: pd.Series, min_sd: float = 1e-6) -> pd.Series:
    """z-score of each value against the same calendar month's mean/sd."""
    g = s.groupby(s.index.month)
    mu, sd = g.transform("mean"), g.transform("std").clip(lower=min_sd)
    return (s - mu) / sd


def trailing_surge_z(s: pd.Series, window: int = 24, min_periods: int = 12) -> pd.Series:
    """Time-safe: compare month t with the PREVIOUS `window` months only."""
    prev = s.shift(1)
    mu = prev.rolling(window, min_periods=min_periods).mean()
    sd = prev.rolling(window, min_periods=min_periods).std().clip(lower=1.0)
    return (s - mu) / sd


def build_driver_table(climate: pd.DataFrame, economic: pd.DataFrame,
                       acled: pd.DataFrame) -> pd.DataFrame:
    c = climate.assign(month=pd.to_datetime(climate["month"])).set_index("month").sort_index()
    temp_z = seasonal_z(c["temp_mean"])
    sign = np.where(c.index.month.isin(WARM_MONTHS), 1.0, -1.0)   # hot summer / cold winter => higher demand
    out = pd.DataFrame({"weather_stress_z": temp_z * sign, "temp_seasonal_z": temp_z})
    e = economic.assign(month=pd.to_datetime(economic["month"])).set_index("month").sort_index()
    out["oil_yoy_abs_z"] = e["brent_usd_yoy_z"].abs().reindex(out.index)
    gcol = "gas_europe_usd_yoy_z"
    out["gas_yoy_abs_z"] = e[gcol].abs().reindex(out.index) if gcol in e else np.nan   # needs the Pink Sheet run
    cal = monthly_religious_calendar(out.index)
    out[["ramadan_share", "eid_share", "ramadan_eid_share"]] = cal[["ramadan_share", "eid_share", "ramadan_eid_share"]]
    a = acled.assign(month=pd.to_datetime(acled["month"])).set_index("month").sort_index()
    out["conflict_surge_z"] = trailing_surge_z(a["events"].astype(float)).reindex(out.index)
    return out


def _score(drivers: pd.DataFrame, months: pd.DatetimeIndex, signs: np.ndarray, col: str) -> np.ndarray:
    v = drivers[col].reindex(months).to_numpy(dtype=float)
    return v * signs if col in SIGNED else v


def permutation_test(drivers: pd.DataFrame, flagged: pd.DataFrame, pool_months: pd.DatetimeIndex,
                     col: str, n_perm: int = 5000, seed: int = 7) -> dict:
    """flagged: columns month, sign (+1/-1). Null = same number of months drawn from
    NON-flagged months with the same calendar month and the same anomaly sign."""
    f = flagged.dropna(subset=["month"]).copy()
    f = f[drivers[col].reindex(f["month"]).notna().to_numpy()]
    if len(f) < 5:
        return {"driver": col, "n_flagged": len(f), "observed_mean": np.nan, "p_value": np.nan,
                "status": "INSUFFICIENT_DATA"}
    months = pd.DatetimeIndex(f["month"]); signs = f["sign"].to_numpy(float)
    obs = float(np.nanmean(_score(drivers, months, signs, col)))
    flagged_set = set(months)
    ok = drivers[col].dropna().index
    pool = [m for m in pool_months if m in ok and m not in flagged_set]
    by_cal: dict[int, np.ndarray] = {}
    for k in range(1, 13):
        vals = drivers[col].reindex([m for m in pool if m.month == k]).to_numpy(float)
        by_cal[k] = vals
    rng = np.random.default_rng(seed)
    sims = np.empty(n_perm)
    hits = draws = 0
    for b in range(n_perm):
        acc = []
        for m, sg in zip(months, signs):
            arr = by_cal[m.month]
            if len(arr) == 0:
                continue
            x = rng.choice(arr)
            x = x * sg if col in SIGNED else x
            acc.append(x); draws += 1; hits += int(x >= support_threshold(col))
        sims[b] = np.mean(acc) if acc else np.nan
    p = float((1 + np.sum(sims >= obs)) / (1 + np.sum(~np.isnan(sims))))
    return {"driver": col, "n_flagged": len(f), "observed_mean": obs,
            "null_mean": float(np.nanmean(sims)), "p_value": p,
            "chance_rate_support": hits / draws if draws else np.nan, "status": "OK"}


def holm(pvals: list[float]) -> list[float]:
    idx = [i for i, p in enumerate(pvals) if not np.isnan(p)]
    order = sorted(idx, key=lambda i: pvals[i])
    adj = [np.nan] * len(pvals); running = 0.0; m = len(order)
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * pvals[i]); adj[i] = min(1.0, running)
    return adj


def class_level_tests(anoms: pd.DataFrame, drivers: pd.DataFrame,
                      pool_by_series: dict[str, pd.DatetimeIndex], **kw) -> pd.DataFrame:
    rows = []
    for serie, g in anoms.groupby("type_serie"):
        f = pd.DataFrame({"month": g["month"], "sign": np.where(g["direction_value"] >= 0, 1.0, -1.0)})
        res = [permutation_test(drivers, f, pool_by_series[serie], col, **kw) for col in DRIVERS]
        adj = holm([r["p_value"] for r in res])
        for r, a in zip(res, adj):
            rows.append({"series": serie, **r, "p_holm": a})
    return pd.DataFrame(rows)


def episode_evidence(episodes: pd.DataFrame, windows: pd.DataFrame, anoms: pd.DataFrame,
                     drivers: pd.DataFrame, coverage: pd.DataFrame) -> pd.DataFrame:
    sign = anoms.set_index(["type_serie", "month"])["direction_value"].apply(lambda v: 1.0 if v >= 0 else -1.0)
    topical = coverage.set_index("year")["topical_stories"].to_dict()
    rows = []
    for ep in episodes.itertuples():
        w = windows[windows.episode_id == ep.episode_id]
        a_m = w[w.phase == "anomaly"]["month"]; a_m = pd.DatetimeIndex(pd.to_datetime(a_m))
        l_m = pd.DatetimeIndex(pd.to_datetime(w[w.phase != "anomaly"]["month"]))
        flagged = [m for m in a_m if (ep.series, m) in sign.index]
        sg = np.array([sign[(ep.series, m)] for m in flagged]) if flagged else np.array([])
        row = {"episode_id": ep.episode_id, "series": ep.series, "start": ep.start, "end": ep.end,
               "direction": ep.direction, "n_flagged_months": len(flagged),
               "max_abs_stl_z": ep.max_abs_stl_z, "n_confirmed": ep.n_confirmed}
        support = []
        for col in DRIVERS:
            if len(flagged):
                v = _score(drivers, pd.DatetimeIndex(flagged), sg, col)
                aligned = float(np.nanmean(v)) if np.isfinite(v).any() else np.nan
            else:
                aligned = np.nan
            lead = drivers[col].reindex(l_m).mean() if len(l_m) else np.nan
            row[f"{col}_anomaly"] = aligned
            row[f"{col}_lead_raw"] = lead
            if np.isfinite(aligned) and aligned >= support_threshold(col):
                support.append(LABEL[col])
        row["covid_overlap"] = bool(len(set(a_m) & set(COVID_MONTHS)) or len(set(l_m) & set(COVID_MONTHS)))
        row["news_topical_stories_year"] = topical.get(ep.start.year)
        row["news_check_feasible"] = bool((topical.get(ep.start.year) or 0) >= MIN_TOPICAL_STORIES)
        have_any = any(np.isfinite(row[f"{c}_anomaly"]) for c in DRIVERS)
        row["consistent_with"] = ";".join(support)
        if not have_any:
            row["evidence_level"] = "NO_DRIVER_DATA"
        elif row["covid_overlap"]:
            row["evidence_level"] = "CONFOUNDED_COVID" + (";" + row["consistent_with"] if support else "")
        elif support:
            row["evidence_level"] = "CONSISTENT_WITH_" + "+".join(s.upper() for s in support)
        else:
            row["evidence_level"] = "UNEXPLAINED_BY_AVAILABLE_DRIVERS"
        rows.append(row)
    return pd.DataFrame(rows)
