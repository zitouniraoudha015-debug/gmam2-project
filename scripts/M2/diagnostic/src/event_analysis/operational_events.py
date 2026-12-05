"""Operational events (plant outages, fuel/gas supply, grid incidents, maintenance, tariffs).

Hand-curated, like policy_events, but it CAN change an episode's evidence level -- only when a row is
`verified` (an official or primary source URL is recorded). Unverified rows are shown as candidates.

Workflow: worksheet (pre-filled from tagged news headlines) -> human review -> import -> data/reference/operational_events.csv
Nothing here invents events: a row exists only if a person marked it 'y' in the worksheet.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from .episode_report import tag_text

DEFAULT_PATH = Path("data/reference/operational_events.csv")
CATEGORIES = ["plant_outage", "grid_incident", "fuel_gas_supply", "maintenance", "tariff_subsidy", "import_export", "other"]
SERIES = {"consommation", "production", "both"}
COLUMNS = ["date_start", "date_end", "category", "series_affected", "title", "detail", "source_name", "source_url", "verified"]
OPERATIONAL_TAGS = {"electricity_outage", "fuel_gas_supply"}


def load_operational_events(path=DEFAULT_PATH) -> pd.DataFrame:
    p = Path(path)
    if not p.exists():
        return pd.DataFrame(columns=COLUMNS)
    df = pd.read_csv(p)
    miss = [c for c in ("date_start", "category", "series_affected", "title") if c not in df.columns]
    if miss:
        raise ValueError(f"operational events file lacks columns: {miss}")
    for c in COLUMNS:
        if c not in df.columns:
            df[c] = ""
    df["date_start"] = pd.to_datetime(df["date_start"], errors="coerce")
    df["date_end"] = pd.to_datetime(df["date_end"], errors="coerce").fillna(df["date_start"])
    bad = df[df["date_start"].isna() | ~df["category"].isin(CATEGORIES) | ~df["series_affected"].isin(SERIES)]
    if len(bad):
        raise ValueError(f"{len(bad)} invalid row(s) (date/category/series_affected), first: {bad.index[0] + 2}")
    df["verified"] = df["verified"].astype(str).str.lower().eq("true") & df["source_url"].astype(str).str.startswith("http")
    return df.sort_values("date_start").reset_index(drop=True)


def operational_in_window(events: pd.DataFrame, start, end, series: str) -> list[dict]:
    """Events whose [date_start, date_end] overlaps [start, end] and that affect `series` (or both)."""
    if events.empty:
        return []
    m = (events["date_end"] >= pd.Timestamp(start)) & (events["date_start"] <= pd.Timestamp(end))
    m &= events["series_affected"].isin([series, "both"])
    return events[m].to_dict("records")


def suggested_searches(series: str, window_start, window_end) -> str:
    months = pd.date_range(window_start, window_end, freq="MS").strftime("%Y-%m").tolist()
    key = "panne OR coupure OR délestage" if series == "consommation" else "arrêt centrale OR panne OR approvisionnement gaz"
    return (f"site:steg.com.tn communiqué {months[0]}..{months[-1]} | site:energiemines.gov.tn | "
            f"STEG {key} | الستاغ انقطاع الكهرباء | Observatoire National de l'Energie bulletin | Med-TSO")


def build_worksheet(episodes: pd.DataFrame, evid: pd.DataFrame, articles_path, tiers=("confirmed", "strong"),
                    per_episode: int = 8) -> pd.DataFrame:
    """One row per candidate headline (tagged outage / fuel-gas supply) inside a confirmed/strong episode window,
    plus one 'manual search' row per episode. Review columns are left blank."""
    arts = [json.loads(l) for l in Path(articles_path).open(encoding="utf-8")] if Path(articles_path).exists() else []
    sel = evid[evid["severity_tier"].astype(str).str.lower().isin(tiers)]
    rows = []
    for ev in sel.itertuples():
        ep = episodes.loc[ev.episode_id]
        lo, hi = pd.Timestamp(ep.window_start), pd.Timestamp(ep.window_end) + pd.offsets.MonthEnd(0)
        seen, cands = set(), []
        for a in arts:
            try:
                d = pd.Timestamp(a.get("published"))
            except Exception:
                continue
            if not (lo <= d <= hi) or not a.get("title"):
                continue
            tags = OPERATIONAL_TAGS & set(tag_text(a["title"]))
            key = a["title"].strip().lower()[:80]
            if tags and key not in seen:
                seen.add(key)
                cands.append((abs((d - pd.Timestamp(ep.start)).days), d, a, sorted(tags)))
        cands.sort(key=lambda x: x[0])
        base = {"episode_id": ev.episode_id, "series": ev.series, "window": f"{lo:%Y-%m}..{hi:%Y-%m}", "direction": ev.direction}
        rows.append({**base, "kind": "manual_search", "published": "", "headline": suggested_searches(ev.series, lo, hi), "url": "",
                     "publisher": "", "tags": ""})
        for _, d, a, tags in cands[:per_episode]:
            rows.append({**base, "kind": "news_candidate", "published": f"{d:%Y-%m-%d}", "headline": a["title"], "url": a.get("url", ""),
                         "publisher": a.get("publisher", ""), "tags": ",".join(tags)})
    w = pd.DataFrame(rows)
    for c in ("keep_y_n", "category", "series_affected", "date_start", "date_end", "official_source_name", "official_source_url", "notes"):
        w[c] = ""
    return w


def worksheet_to_events(ws: pd.DataFrame) -> pd.DataFrame:
    """Rows marked keep_y_n == 'y' become events. verified=true only if an official_source_url is given."""
    k = ws[ws["keep_y_n"].astype(str).str.strip().str.lower().eq("y")].copy()
    out = pd.DataFrame({
        "date_start": k["date_start"].where(k["date_start"].astype(str).str.len() > 0, k["published"]),
        "date_end": k["date_end"], "category": k["category"], "series_affected": k["series_affected"].where(
            k["series_affected"].astype(str).str.len() > 0, k["series"]),
        "title": k["headline"], "detail": k["notes"],
        "source_name": k["official_source_name"].where(k["official_source_name"].astype(str).str.len() > 0, k["publisher"]),
        "source_url": k["official_source_url"].where(k["official_source_url"].astype(str).str.startswith("http"), k["url"]),
        "verified": k["official_source_url"].astype(str).str.startswith("http")})
    out["verified"] = out["verified"].astype(str).str.lower()
    return out.reset_index(drop=True)
