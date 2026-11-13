"""Curated series access on top of the tidy table (see clean.py).  Pure functions, no web framework.

`pull()` pools every row matching a label pattern (the same quantity is labelled differently in each report),
keeps ONE value per year (most recent report wins) and records the dropped older values in CONFLICTS so that
they can be written to the quality report.
"""
from __future__ import annotations
import functools, re
import pandas as pd
from . import clean

CONFLICTS: list[dict] = []
NL = chr(10)


@functools.lru_cache(maxsize=1)
def tidy() -> pd.DataFrame:
    path = clean.OUT / "clean" / "kabil_tidy.csv"
    if path.exists():
        return pd.read_csv(path)
    df, conf, log = clean.load_tidy()
    clean.write_report(df, conf, log)
    return df


def _leaf(c: str) -> str:
    """Last segment of a criteria label ('A — B — X > Y' -> 'Y')."""
    return re.split(r" — |> ", c)[-1].strip()


def rows(dataset: str | None = None, pattern: str = "", kind: str = "absolute", unit: str | None = None,
         table: str | None = None, exclude: str | None = None, theme: str | None = None, leaf: str | None = None, report: int | None = None) -> pd.DataFrame:
    d = tidy()
    if dataset: d = d[d.dataset.str.contains(dataset)]
    if theme: d = d[d.theme == theme]
    if kind: d = d[d.kind == kind]
    if unit: d = d[d.unit == unit]
    if pattern: d = d[d.criteria.str.contains(pattern, case=False, regex=True)]
    if exclude: d = d[~d.criteria.str.contains(exclude, case=False, regex=True)]
    if report: d = d[d.report == report]
    if leaf: d = d[d.criteria.map(_leaf).str.fullmatch(leaf, case=False)]
    if table: d = d[d.table.fillna("").str.contains(table, case=False, regex=True)]
    return d.dropna(subset=["year"])


def pull(name: str, dataset: str | None = None, pattern: str = "", unit: str | None = None, table: str | None = None,
         exclude: str | None = None, kind: str = "absolute", theme: str | None = None, single_report: bool = False, leaf: str | None = None, report: int | None = None) -> pd.Series:
    """One value per year; latest report wins.  single_report=True keeps only the newest report that has the series
    (needed for rebased indices)."""
    d = rows(dataset, pattern, kind, unit, table, exclude, theme, leaf, report)
    if d.empty:
        return pd.Series(dtype=float, name=name)
    if single_report:
        d = d[d.report == d.report.max()]
    d = d.sort_values(["year", "report"], ascending=[True, False])
    for y, g in d.groupby("year"):
        if len(g) > 1 and g.report.nunique() > 1:
            for _, o in g.iloc[1:].iterrows():
                if o.report != g.iloc[0].report:
                    CONFLICTS.append(dict(series=name, year=int(y), kept=g.iloc[0].value, kept_report=int(g.iloc[0].report),
                                          dropped=o.value, dropped_report=int(o.report)))
    out = d.drop_duplicates("year").set_index("year").value.sort_index()
    out.index = out.index.astype(int); out.name = name
    return out


def latest(s: pd.Series) -> tuple[int, float]:
    s = s.dropna(); return int(s.index[-1]), float(s.iloc[-1])


def write_conflicts() -> None:
    """Merge this run's stitching conflicts into clean/series_conflicts.csv and the quality report (section between markers)."""
    path = clean.OUT / "clean" / "series_conflicts.csv"
    new = pd.DataFrame(CONFLICTS)
    old = pd.read_csv(path) if path.exists() else pd.DataFrame()
    allc = pd.concat([old, new], ignore_index=True).drop_duplicates(["series", "year", "kept_report", "dropped_report", "kept", "dropped"]) if len(new) or len(old) else new
    if allc.empty:
        allc = pd.DataFrame(columns=["series", "year", "kept", "kept_report", "dropped", "dropped_report"])
    allc.to_csv(path, index=False, encoding="utf-8")
    rev = allc[(allc.kept - allc.dropped).abs() > 1e-9]
    sec = ["<!-- series-conflicts -->", "", "## Conflicts found while stitching chart series (same quantity, different report labels)", "",
           f"{len(allc)} (series, year) values appear in two reports; {len(rev)} differ. The most recent report is used in every chart. Full list: `clean/series_conflicts.csv`.", "",
           "| series | year | used (report) | dropped (report) |", "|---|---:|---|---|"]
    for _, r in rev.reindex((rev.kept - rev.dropped).abs().sort_values(ascending=False).index).head(25).iterrows():
        sec.append(f"| {r.series} | {r.year} | {r.kept:g} ({r.kept_report}) | {r.dropped:g} ({r.dropped_report}) |")
    sec += ["", "<!-- /series-conflicts -->"]
    rp = clean.OUT / "quality_report.md"
    txt = rp.read_text(encoding="utf-8") if rp.exists() else ""
    if "<!-- series-conflicts -->" in txt:
        a = txt.index("<!-- series-conflicts -->"); b = txt.index("<!-- /series-conflicts -->") + len("<!-- /series-conflicts -->")
        txt = txt[:a] + NL.join(sec) + txt[b:]
    else:
        txt += NL + NL + NL.join(sec) + NL
    rp.write_text(txt, encoding="utf-8")
