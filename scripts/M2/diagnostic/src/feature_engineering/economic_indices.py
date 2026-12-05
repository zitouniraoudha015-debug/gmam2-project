"""
Economic driver indices for M2 attribution.

Honours configs/analysis.yaml: annual data is NEVER forward-filled into months.
  * MONTHLY market series (oil, gas, coal) -> monthly index with level,
    m/m %, y/y % and a y/y z-score (how unusual the yearly move was vs history).
  * ANNUAL macro series (GDP growth, inflation, unemployment, ...) -> kept annual;
    attached to an episode by calendar year (episode start year and the year of
    its window start, which can differ when the lead window crosses New Year).
    Values from the current year onward are flagged `is_projection` (IMF DataMapper
    mixes WEO projections with actuals -- known limitation in IMPLEMENTATION_STATUS).
"""
from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd


def to_monthly(records: list[dict], value_key: str = "value", date_key: str = "date") -> pd.Series:
    """Raw records (daily or monthly, values may be str/None) -> monthly mean Series.
    A month with no valid observation stays NaN."""
    df = pd.DataFrame(records)
    if df.empty:
        return pd.Series(dtype=float)
    df["v"] = pd.to_numeric(df[value_key], errors="coerce")       # EIA sends strings
    raw = df[date_key].astype(str).str.strip()
    # Pink Sheet uses '1960M01'; EIA uses '2020-01'; FRED uses '2020-01-31'. Normalise all to ISO dates.
    iso = (raw.str.replace(r"^(\d{4})M(\d{2})$", r"\1-\2-01", regex=True)
              .str.replace(r"^(\d{4})-(\d{2})$", r"\1-\2-01", regex=True)
              .str.replace(r"^(\d{4})(\d{2})$", r"\1-\2-01", regex=True))
    df["d"] = pd.to_datetime(iso, errors="coerce")
    if df["d"].isna().all():
        raise ValueError(f"No parseable dates; examples: {raw.head(3).tolist()}")
    df = df.dropna(subset=["d"])
    s = df.groupby(df["d"].dt.to_period("M").dt.to_timestamp())["v"].mean()
    return s.reindex(pd.date_range(s.index.min(), s.index.max(), freq="MS"))


def market_index(series: dict[str, pd.Series]) -> pd.DataFrame:
    out = pd.DataFrame(index=sorted(set().union(*[s.index for s in series.values()])))
    for name, s in series.items():
        s = s.reindex(out.index)
        out[f"{name}"] = s
        out[f"{name}_mom_pct"] = s.pct_change(1, fill_method=None) * 100
        yoy = s.pct_change(12, fill_method=None) * 100
        out[f"{name}_yoy_pct"] = yoy
        sd = yoy.std(ddof=0)
        out[f"{name}_yoy_z"] = (yoy - yoy.mean()) / sd if sd and not np.isnan(sd) else np.nan
    out.index.name = "month"
    return out.reset_index()


def annual_table(records_by_indicator: dict[str, list[dict]], current_year: int | None = None) -> pd.DataFrame:
    cy = current_year or date.today().year
    parts = []
    for name, recs in records_by_indicator.items():
        df = pd.DataFrame(recs)
        if df.empty:
            continue
        df["year"] = pd.to_numeric(df["date"].astype(str).str[:4], errors="coerce")
        df["value"] = pd.to_numeric(df["value"], errors="coerce")
        s = df.dropna(subset=["year"]).groupby("year")["value"].last()
        parts.append(s.rename(name))
    if not parts:
        return pd.DataFrame(columns=["year", "is_projection"])
    t = pd.concat(parts, axis=1).sort_index()
    t.index = t.index.astype(int)
    t.index.name = "year"
    t = t.reset_index()
    t["is_projection"] = t["year"] >= cy
    return t


def attach_annual(episodes: pd.DataFrame, annual: pd.DataFrame, prefix: str = "macro_") -> pd.DataFrame:
    """One row per episode with annual values for the episode-start year and the
    window-start year, plus a flag if any used year is a projection or missing."""
    a = annual.set_index("year")
    cols = [c for c in a.columns if c != "is_projection"]
    rows = []
    for r in episodes.itertuples():
        row = {"episode_id": r.episode_id}
        used, missing = [], False
        for tag, yr in (("start_year", pd.Timestamp(r.start).year), ("window_year", pd.Timestamp(r.window_start).year)):
            if tag == "window_year" and yr == pd.Timestamp(r.start).year:
                continue                                   # same year: don't duplicate columns
            used.append(yr)
            for c in cols:
                v = a[c].get(yr, np.nan)
                row[f"{prefix}{c}_{tag}"] = v
                missing |= bool(pd.isna(v))
        row[f"{prefix}uses_projection"] = bool(any(a["is_projection"].get(y, False) for y in used))
        row[f"{prefix}has_missing"] = missing
        rows.append(row)
    return pd.DataFrame(rows)