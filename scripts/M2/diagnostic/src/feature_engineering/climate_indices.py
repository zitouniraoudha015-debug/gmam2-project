"""
Daily climate records -> monthly national climate index (for M2 attribution).

Per location: monthly mean/max temp, HDD/CDD (base 18 C on daily mean), hot days
(Tmax >= 38 C), precipitation total. National value = weighted mean over
locations (WEIGHTS are an explicit ASSUMPTION, roughly proportional to
population/demand centres; edit freely). Anomalies are z-scores against the
month-of-year climatology of the baseline period (default 1991-2020, the WMO
standard normal), so 'unusual' means unusual for that calendar month.
Missing days are never imputed; months with <80% valid days become NaN.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

LOCATIONS = {  # name: (lat, lon, weight)  -- weights = assumption
    "Tunis": (36.80, 10.18, 0.35), "Sfax": (34.74, 10.76, 0.20),
    "Sousse": (35.83, 10.64, 0.15), "Gabes": (33.88, 10.10, 0.10),
    "Gafsa": (34.43, 8.78, 0.10), "Tozeur": (33.92, 8.13, 0.10),
}
BASE_C, HOT_TMAX, MIN_VALID = 18.0, 38.0, 0.8


def monthly_by_location(daily: pd.DataFrame) -> pd.DataFrame:
    d = daily.copy()
    d["date"] = pd.to_datetime(d["date"])
    d["month"] = d["date"].dt.to_period("M").dt.to_timestamp()
    t = pd.to_numeric(d["temperature_2m_mean"], errors="coerce")
    d["hdd"] = (BASE_C - t).clip(lower=0)
    d["cdd"] = (t - BASE_C).clip(lower=0)
    d["hot_day"] = (pd.to_numeric(d["temperature_2m_max"], errors="coerce") >= HOT_TMAX).astype(float)
    d.loc[pd.to_numeric(d["temperature_2m_max"], errors="coerce").isna(), "hot_day"] = np.nan
    g = d.groupby(["location", "month"])
    m = g.agg(temp_mean=("temperature_2m_mean", "mean"), temp_max=("temperature_2m_max", "mean"),
              hdd=("hdd", "sum"), cdd=("cdd", "sum"), hot_days=("hot_day", "sum"),
              precip_mm=("precipitation_sum", "sum"), n_valid=("temperature_2m_mean", "count"),
              n_days=("date", "size")).reset_index()
    full = m["month"].dt.days_in_month
    m["valid_share"] = m["n_valid"] / full
    bad = m["valid_share"] < MIN_VALID
    m.loc[bad, ["temp_mean", "temp_max", "hdd", "cdd", "hot_days", "precip_mm"]] = np.nan
    return m


def national_index(by_loc: pd.DataFrame, weights: dict[str, float] | None = None,
                   baseline: tuple[int, int] = (1991, 2020)) -> pd.DataFrame:
    w = weights or {k: v[2] for k, v in LOCATIONS.items()}
    cols = ["temp_mean", "temp_max", "hdd", "cdd", "hot_days", "precip_mm"]
    b = by_loc[by_loc["location"].isin(w)].copy()
    b["w"] = b["location"].map(w)
    out = {}
    for c in cols:
        ok = b.dropna(subset=[c])
        out[c] = (ok[c] * ok["w"]).groupby(ok["month"]).sum() / ok["w"].groupby(ok["month"]).sum()
    n = pd.DataFrame(out).sort_index()
    n["n_locations"] = b.dropna(subset=["temp_mean"]).groupby("month")["location"].nunique()
    moy = n.index.month
    base = n[(n.index.year >= baseline[0]) & (n.index.year <= baseline[1])]
    for c in ["temp_mean", "temp_max", "cdd", "hdd", "precip_mm"]:
        mu = base.groupby(base.index.month)[c].mean()
        sd = base.groupby(base.index.month)[c].std(ddof=0).replace(0, np.nan)
        n[f"{c}_anom"] = n[c] - mu.reindex(moy).values
        n[f"{c}_z"] = n[f"{c}_anom"] / sd.reindex(moy).values
    n.index.name = "month"
    return n.reset_index()


def cross_check(a: pd.DataFrame, b: pd.DataFrame, col: str = "temp_mean") -> dict:
    """Agreement between two sources' national monthly series (e.g. Open-Meteo vs NASA)."""
    j = a[["month", col]].merge(b[["month", col]], on="month", suffixes=("_a", "_b")).dropna()
    if len(j) < 12:
        return {"n_months": len(j), "warning": "too few overlapping months"}
    return {"n_months": len(j), "corr": float(j[f"{col}_a"].corr(j[f"{col}_b"])),
            "mean_bias_a_minus_b": float((j[f"{col}_a"] - j[f"{col}_b"]).mean())}
