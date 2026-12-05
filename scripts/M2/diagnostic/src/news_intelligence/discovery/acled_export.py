"""
ACLED export loader (offline alternative to the API).

Reads a CSV/XLSX downloaded from ACLED's Data Export Tool and builds a MONTHLY
conflict-intensity index for Tunisia, aligned with the M2 monthly anomaly grid.

Supports both export shapes (auto-detected, column names matched
case-insensitively, so minor header changes do not break it):
  * Aggregated (Open/Research tiers): weekly counts per Admin1 / event type
      expected columns: a date column (WEEK / week / event_date),
      EVENTS, FATALITIES, optional EVENT_TYPE, ADMIN1, COUNTRY
  * Event-level: one row per event
      expected columns: event_date, event_type, fatalities, optional admin1, country

Output columns (one row per month, YYYY-MM-01):
  month, events, fatalities, protest_events, violence_events,
  riot_events, strategic_events, events_3m_avg, conflict_zscore, n_source_rows
Months with no rows inside the covered period are 0 (ACLED recorded none); months
outside the file's date coverage are NOT emitted, so coverage gaps stay visible.

NOTE: schema written from ACLED documentation, not from a real export yet --
run scripts/check_acled_export.py on your file and report any warning.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

_DATE_CANDIDATES = ["event_date", "week", "week_start", "date", "month"]
_EVENTS_CANDIDATES = ["events", "event_count", "n_events"]
_FATAL_CANDIDATES = ["fatalities", "fatality_count"]
_TYPE_CANDIDATES = ["event_type", "disorder_type"]

_TYPE_GROUPS = {
    "protest_events": ("protest",),
    "riot_events": ("riot",),
    "violence_events": ("battle", "violence against civilians", "explosions", "remote violence"),
    "strategic_events": ("strategic",),
}


def _pick(cols: dict[str, str], candidates: list[str]) -> str | None:
    for c in candidates:
        if c in cols:
            return cols[c]
    return None


def _parse_dates(col: pd.Series) -> tuple[pd.Series, str | None]:
    """ACLED exports use DD/MM/YYYY (verified on a real aggregated export), not US
    MM/DD. Infer the slash-format from the data itself: a first part > 12 means
    day-first, a second part > 12 means month-first. Fully ambiguous -> day-first + warning."""
    txt = col.astype(str).str.strip()
    parts = txt.str.extract(r"^(\d{1,2})/(\d{1,2})/(\d{4})")
    if parts.notna().all(axis=1).mean() > 0.9:
        a, b = parts[0].astype(float), parts[1].astype(float)
        if (a > 12).any() and not (b > 12).any():
            fmt, note = "%d/%m/%Y", None
        elif (b > 12).any() and not (a > 12).any():
            fmt, note = "%m/%d/%Y", None
        elif (a > 12).any() and (b > 12).any():
            raise ValueError("Dates mix DD/MM and MM/DD formats; cannot parse safely.")
        else:
            fmt, note = "%d/%m/%Y", "Slash dates fully ambiguous; assumed DD/MM/YYYY (ACLED default)."
        return pd.to_datetime(txt, format=fmt, errors="coerce"), note
    return pd.to_datetime(txt, errors="coerce"), None


def load_acled_export(path: str | Path, country: str = "Tunisia") -> tuple[pd.DataFrame, list[str]]:
    """Return (monthly_index, warnings)."""
    path = Path(path)
    warnings: list[str] = []
    if not path.exists():
        raise FileNotFoundError(f"ACLED export not found: {path}")
    df = pd.read_excel(path) if path.suffix.lower() in {".xlsx", ".xls"} else pd.read_csv(path)
    if df.empty:
        raise ValueError("ACLED export is empty.")

    cols = {c.strip().lower(): c for c in df.columns}
    date_col = _pick(cols, _DATE_CANDIDATES)
    if date_col is None:
        raise ValueError(f"No date column found. Columns: {list(df.columns)}")
    ev_col = _pick(cols, _EVENTS_CANDIDATES)
    fat_col = _pick(cols, _FATAL_CANDIDATES)
    type_col = _pick(cols, _TYPE_CANDIDATES)

    if "country" in cols:
        before = len(df)
        df = df[df[cols["country"]].astype(str).str.strip().str.lower() == country.lower()]
        if len(df) < before:
            warnings.append(f"Filtered {before - len(df)} rows not belonging to {country}.")
    if df.empty:
        raise ValueError(f"No rows for country '{country}' in export.")

    df = df.copy()
    df["_date"], date_note = _parse_dates(df[date_col])
    if date_note:
        warnings.append(date_note)
    bad = int(df["_date"].isna().sum())
    if bad:
        warnings.append(f"Dropped {bad} rows with unparseable dates.")
        df = df.dropna(subset=["_date"])
    df["_month"] = df["_date"].dt.to_period("M").dt.to_timestamp()

    # Aggregated exports carry an EVENTS count; event-level exports = 1 per row.
    df["_events"] = pd.to_numeric(df[ev_col], errors="coerce").fillna(0) if ev_col else 1
    if not ev_col:
        mode = "event-level"
    else:
        mode = "aggregated"
    df["_fat"] = pd.to_numeric(df[fat_col], errors="coerce").fillna(0) if fat_col else 0
    if not fat_col:
        warnings.append("No fatalities column; fatalities set to 0 (unknown, not zero deaths).")

    if type_col:
        t = df[type_col].astype(str).str.lower()
        for name, keys in _TYPE_GROUPS.items():
            df[name] = df["_events"].where(t.apply(lambda s: any(k in s for k in keys)), 0)
    else:
        warnings.append("No event-type column; per-type counts omitted.")
        for name in _TYPE_GROUPS:
            df[name] = float("nan")

    agg = {"_events": "sum", "_fat": "sum", date_col: "size"}
    agg.update({n: "sum" for n in _TYPE_GROUPS})
    m = df.groupby("_month").agg(agg).rename(
        columns={"_events": "events", "_fat": "fatalities", date_col: "n_source_rows"})
    full = pd.date_range(m.index.min(), m.index.max(), freq="MS")
    m = m.reindex(full)
    m["n_source_rows"] = m["n_source_rows"].fillna(0).astype(int)
    m = m.fillna({"events": 0, "fatalities": 0, **{n: 0 for n in _TYPE_GROUPS}}) if type_col \
        else m.fillna({"events": 0, "fatalities": 0})
    m["events_3m_avg"] = m["events"].rolling(3, min_periods=1).mean()
    sd = m["events"].std(ddof=0)
    m["conflict_zscore"] = (m["events"] - m["events"].mean()) / sd if sd > 0 else 0.0
    m.index.name = "month"
    out = m.reset_index()
    warnings.append(f"Detected {mode} export; coverage {out['month'].min():%Y-%m} to {out['month'].max():%Y-%m}.")
    return out, warnings