"""
Anomaly episodes and analysis windows (M2 -> TEI bridge).

Reads the M2 fusion output (`liste_anomalies_a_diagnostiquer.csv`) and:
  1. groups consecutive anomalous months of the SAME series into episodes
     (a gap of >1 month starts a new episode);
  2. expands every episode into a window = `lead_months` months before the
     first anomalous month (long-term causes) + the episode months;
  3. flags overlap between consumption and production episodes;
  4. can attach any monthly driver index (climate, economic, conflict...) and
     summarise it per phase (lead vs anomaly) relative to the full-sample norm.

Nothing here asserts causation: it only prepares aligned evidence.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

SERIES_CODE = {"consommation": "CONS", "production": "PROD"}


def load_anomaly_list(path: str | Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    need = {"type_serie", "month", "final_status"}
    missing = need - set(df.columns)
    if missing:
        raise ValueError(f"Anomaly file lacks columns: {sorted(missing)}")
    df = df.copy()
    df["month"] = pd.PeriodIndex(df["month"].astype(str), freq="M").to_timestamp()
    z = pd.to_numeric(df.get("stl_z"), errors="coerce")
    zr = pd.to_numeric(df.get("z_robust_value"), errors="coerce")
    df["direction_value"] = z.fillna(zr)
    df["direction"] = np.where(df["direction_value"] > 0, "above_expected",
                       np.where(df["direction_value"] < 0, "below_expected", "unknown"))
    return df.sort_values(["type_serie", "month"]).reset_index(drop=True)


def build_episodes(anoms: pd.DataFrame, lead_months: int = 2) -> pd.DataFrame:
    rows = []
    for serie, g in anoms.groupby("type_serie"):
        g = g.sort_values("month")
        gap = g["month"].dt.to_period("M").astype("int64").diff().fillna(1)
        g = g.assign(_ep=(gap > 1).cumsum())
        for _, e in g.groupby("_ep"):
            start, end = e["month"].min(), e["month"].max()
            dirs = e["direction"].unique().tolist()
            rows.append({
                "episode_id": f"{SERIES_CODE.get(serie, serie[:4].upper())}-{start:%Y-%m}",
                "series": serie,
                "start": start, "end": end,
                "window_start": start - pd.DateOffset(months=lead_months),
                "window_end": end,
                "n_anomalous_months": len(e),
                "anomalous_months": ";".join(e["month"].dt.strftime("%Y-%m")),
                "n_confirmed": int((e["final_status"] == "anomalie_confirmee").sum()),
                "best_priority": int(pd.to_numeric(e.get("priority_level"), errors="coerce").min()),
                "direction": dirs[0] if len(dirs) == 1 else "mixed",
                "max_abs_stl_z": float(e["direction_value"].abs().max()),
            })
    ep = pd.DataFrame(rows).sort_values(["window_start", "series"]).reset_index(drop=True)
    overlap = []
    for i, r in ep.iterrows():
        o = ep[(ep.series != r.series) & (ep.window_start <= r.window_end) & (ep.window_end >= r.window_start)]
        overlap.append(";".join(o.episode_id))
    ep["overlaps_with"] = overlap
    return ep


def build_windows(episodes: pd.DataFrame, anoms: pd.DataFrame, lead_months: int = 2) -> pd.DataFrame:
    rows = []
    flagged = {(r.type_serie, r.month) for r in anoms.itertuples()}
    for r in episodes.itertuples():
        for m in pd.date_range(r.window_start, r.window_end, freq="MS"):
            lag = (m.to_period("M") - r.start.to_period("M")).n
            rows.append({
                "episode_id": r.episode_id, "series": r.series, "month": m,
                "phase": f"lead_{lag}" if lag < 0 else "anomaly",
                "months_before_start": max(0, -lag),
                "is_flagged_month": (r.series, m) in flagged,
            })
    return pd.DataFrame(rows)


def summarize_index(windows: pd.DataFrame, index_df: pd.DataFrame, columns: list[str],
                    prefix: str) -> pd.DataFrame:
    """Per-episode mean of each index column in the lead and anomaly phases,
    plus its full-sample z-score (so 'unusual' is relative to history)."""
    idx = index_df.copy()
    idx["month"] = pd.to_datetime(idx["month"])
    w = windows.merge(idx[["month"] + columns], on="month", how="left")
    w["_grp"] = np.where(w["phase"] == "anomaly", "anomaly", "lead")
    mu, sd = idx[columns].mean(), idx[columns].std(ddof=0).replace(0, np.nan)
    out = w.groupby(["episode_id", "_grp"])[columns].mean().unstack("_grp")
    out.columns = [f"{prefix}{c}_{g}" for c, g in out.columns]
    for c in columns:
        for g in ("lead", "anomaly"):
            col = f"{prefix}{c}_{g}"
            if col in out:
                out[f"{col}_z"] = (out[col] - mu[c]) / sd[c]
    cov = w.groupby("episode_id")[columns].apply(lambda d: d.notna().all(axis=1).mean())
    out[f"{prefix}coverage"] = cov.mean(axis=1) if isinstance(cov, pd.DataFrame) else cov
    return out.reset_index()
