"""Cleaning of the STEG annual-report data in data/kabil/dataset_clean.

Pure functions, no web framework.  Usage (from the repo root):
    python -m analysis.kabil.clean
Writes analysis/outputs/kabil/clean/{kabil_tidy.csv, conflicts.csv} and analysis/outputs/kabil/quality_report.md

Rules (decided with the project owner)
  1. Same series + same year in two reports (revised values): keep the MOST RECENT report, log every conflict.
  2. Year "2019-2020" is a *variation column* (change 2019->2020, e.g. 'Var 05/04', 'Variations en GWh'):
     verified on the 2020 report (20217 -> 19742 GWh = -475 GWh).  It gets year=2020 and kind='variation'.
  3. Variation and percent rows never go into absolute-value charts: filter on kind == 'absolute'.
  4. Rows with no year are NOT guessed; they are kept with year=NaN and listed in the report.
"""
from __future__ import annotations
import pathlib, re
import numpy as np, pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "kabil" / "dataset_clean"
OUT = ROOT / "analysis" / "outputs" / "kabil"

UNIT_MAP = {"E3 GWh": "GWh", "millions": "million", "Millions": "million", "MD": "MDT", "‰": "permille"}
SRC_RE = re.compile(r"steg_(\d{4})_fr(?:\s*\|\s*p\.\s*(\d+))?(?:\s*\|\s*(.*))?$")
VAR_RE = re.compile(r"(?<![a-zà-ÿ])(var|variations?)(?![a-zà-ÿ])", re.I)
THEME_FALLBACK = "energy"


def _norm_criteria(s: str) -> str:
    s = s.replace("*", "").replace("’", "'")
    return re.sub(r"\s+", " ", s).strip().lower()


def load_raw() -> tuple[pd.DataFrame, list[dict]]:
    """Read every themed CSV (+ the two top-level aggregates) and tag them."""
    log: list[dict] = []
    base = DATA / "datasets"
    files = sorted(base.rglob("*.csv"), key=lambda p: (p.parent == base, str(p)))   # themed sub-folders first
    frames = []
    for f in files:
        d = pd.read_csv(f)
        d["dataset"] = f.stem
        d["theme"] = f.parent.name if f.parent != base else None
        d["year_raw"] = d["year"].astype("string")
        d["unit_raw"] = d["unit"]
        frames.append(d)
    df = pd.concat(frames, ignore_index=True)
    n0 = len(df)
    dup = df.duplicated(subset=["year_raw", "criteria", "value", "unit_raw", "source"], keep="first")
    df = df[~dup].reset_index(drop=True)
    log.append(dict(step="rows_loaded", rows=n0, note=f"{len(files)} files"))
    log.append(dict(step="exact_duplicates_dropped", rows=int(dup.sum()),
                    note="identical (year, criteria, value, unit, source); themed file kept first (energy_tunisia / electricity_mix repeat themed rows)"))
    df["topic"] = df.criteria.str.split(" — ").str[0].str.strip()
    t = df.dropna(subset=["theme"]).groupby("topic").theme.agg(lambda s: s.mode().iat[0])
    df["theme"] = df.theme.fillna(df.topic.map(t)).fillna(THEME_FALLBACK)
    return df, log


def _parse_source(df: pd.DataFrame) -> pd.DataFrame:
    p = df.source.str.extract(SRC_RE)
    df["report"] = p[0].astype("Int64")
    df["page"] = pd.to_numeric(p[1], errors="coerce").astype("Int64")
    df["table"] = p[2].str.replace(r"^(Table|Figure):\s*", "", regex=True)
    df["is_figure"] = p[2].fillna("").str.startswith("Figure")
    return df


def clean(df: pd.DataFrame, log: list[dict]) -> pd.DataFrame:
    df = _parse_source(df)
    # ---- year
    yr = df.year_raw
    is_range = yr.str.fullmatch(r"\d{4}-\d{4}").fillna(False).astype(bool)
    df["year_range"] = is_range
    y = np.where(is_range, yr.str[-4:], yr.str.extract(r"^(\d{4})(?:\.0)?$")[0])
    df["year"] = pd.to_numeric(pd.Series(y, index=df.index), errors="coerce").astype("Int64")
    log.append(dict(step="year_range_to_later_year", rows=int(is_range.sum()),
                    note="'YYYY-YYYY' = year-over-year variation column (verified); year := later year, kind := variation"))
    log.append(dict(step="year_missing_unassigned", rows=int(df.year.isna().sum()),
                    note="no year in the source cell; not guessed, excluded from every time-series chart"))
    # ---- unit
    df["unit"] = df.unit_raw.replace(UNIT_MAP)
    bad = df.unit.notna() & ~df.unit.astype(str).str.fullmatch(r"[A-Za-z%/]+(?: [A-Za-z0-9]+)?")
    bad = bad & (df.unit_raw != "‰")
    log.append(dict(step="unit_garbled_set_unknown", rows=int(bad.sum()), note="non-ASCII/garbled unit: " + str(sorted(df.unit_raw[bad].dropna().unique()))))
    df.loc[bad, "unit"] = np.nan
    df.loc[df.unit_raw == "E3 GWh", "unit"] = "GWh"
    n_e3 = int((df.unit_raw == "E3 GWh").sum())
    log.append(dict(step="unit_E3GWh_to_GWh", rows=n_e3, note="verified: 2010 total sales = 13015 (GWh scale)"))
    # customers: millions -> customers; unit-less 'Tension' rows are customers (HT+MT+BT = TOTAL)
    cust = df.criteria.str.startswith("Electricity customers")
    m = cust & (df.unit == "million")
    df.loc[m, "value"] = df.loc[m, "value"] * 1e6
    df.loc[m, "unit"] = "customers"
    isvar = df.criteria.apply(lambda s: bool(VAR_RE.search(s)))
    miss = cust & df.unit.isna() & df.criteria.str.contains("Tension") & ~isvar & ~df.year_range
    df.loc[miss, "unit"] = "customers"
    log.append(dict(step="customers_unit_unified", rows=int(m.sum() + miss.sum()),
                    note=f"{int(m.sum())} 'millions' rows x1e6; {int(miss.sum())} unit-less rows := customers (21+16761+3485308 = 3502090 = TOTAL)"))
    # unit-less rows: adopt the unit of the sibling rows of the SAME source table when they all agree (ignoring % rows)
    sib = df[df.unit.notna() & (df.unit != "%") & ~df.year_range & ~isvar].groupby("source").unit.agg(lambda u: u.iloc[0] if u.nunique() == 1 else np.nan)
    fill = df.unit.isna() & ~df.year_range & ~isvar & ~df.criteria.str.contains("%") & df.source.map(sib).notna()
    df.loc[fill, "unit"] = df.loc[fill, "source"].map(sib)
    log.append(dict(step="unit_inferred_from_same_table", rows=int(fill.sum()),
                    note="unit-less rows given the unit shared by all other non-% rows of the same source table"))
    # label says "number of ..." but the unit column says ktep / km: it is a count
    cnt = df.criteria.str.contains(r"Nombre d[e']|NB DE |Nombre total", case=False, regex=True) & ~df.criteria.str.contains(r"km", case=False, regex=True) & df.unit.isin(["ktep", "km", "MW", "GWh"])
    log.append(dict(step="unit_count_label_fixed", rows=int(cnt.sum()),
                    note="'Nombre de clients/industriels/postes' rows tagged ktep/km -> unit 'count' (the unit column was wrong)"))
    df.loc[cnt, "unit"] = "count"
    br = df.table.fillna("").str.startswith("Nombre de branchements") & df.unit.isna()
    df.loc[br, "unit"] = "connections"
    log.append(dict(step="unit_connections_from_table_title", rows=int(br.sum()),
                    note="table 'Nombre de branchements' (number of connections); parts sum to the total (63886+16295+2085+489 = 82755) -> unit 'connections'"))
    # ---- kind: absolute / percent / variation / index
    var = df.year_range | isvar
    df["kind"] = np.select([var, df.unit == "%", df.unit == "index"], ["variation", "percent", "index"], "absolute")
    df.loc[(df.kind == "absolute") & df.unit.isna(), "kind"] = "unknown_unit"
    log.append(dict(step="kind_counts", rows=len(df), note=str(df.kind.value_counts().to_dict())))
    df["criteria_norm"] = df.criteria.map(_norm_criteria)
    return df


def resolve_overlaps(df: pd.DataFrame, log: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Same series + same year in several REPORTS -> keep the most recent report's row(s); log every conflict.
    Inside one report: identical copies are dropped; rows with the same label but different values (different tables)
    are kept and flagged collision=True (filter by `table` when using them)."""
    key = ["criteria_norm", "unit", "kind", "year"]
    d = df.copy()
    d["collision"] = False
    d["_k"] = d.groupby(key, dropna=False).ngroup()
    d.loc[d.year.isna(), "_k"] = -1
    is_idx = d.kind == "index"
    d.loc[is_idx, "_k"] = -1           # price indices are re-based to 100 in each report: never merge across reports
    log.append(dict(step="index_rows_exempt_from_overlap", rows=int(is_idx.sum()), note="each report re-bases its price indices (first year = 100); rows are kept per report and charts use one report at a time"))
    d["_n"] = d.groupby("_k")["_k"].transform("size")
    rows, drop, n_same_drop, n_coll = [], [], 0, 0
    for _, g in d[(d._n > 1) & (d._k >= 0)].groupby("_k", sort=False):
        rep = g.report.fillna(-1)
        latest = g[rep == rep.max()]
        older = g[rep < rep.max()]
        ref = latest.iloc[0]
        for i, o in older.iterrows():
            drop.append(i)
            rows.append(dict(dataset=ref.dataset, theme=ref.theme, criteria=ref.criteria, unit=ref.unit, kind=ref.kind, year=int(ref.year),
                             kept_report=ref.report, kept_value=ref.value, kept_table=ref.table,
                             dropped_report=o.report, dropped_value=o.value, dropped_table=o.table, diff=ref.value - o.value))
        first_seen = {}
        for i, r in latest.iterrows():
            if round(r.value, 9) in first_seen:
                drop.append(i); n_same_drop += 1
            else:
                first_seen[round(r.value, 9)] = i
        if len(first_seen) > 1:
            for i in first_seen.values():
                d.at[i, "collision"] = True
            n_coll += 1
    conf = pd.DataFrame(rows)
    out = d.drop(index=drop).drop(columns=["_k", "_n"]).reset_index(drop=True)
    changed = int((conf["diff"].abs() > 1e-9).sum()) if len(conf) else 0
    log.append(dict(step="overlap_resolved_keep_latest_report", rows=len(conf),
                    note=f"{len(conf)} (series, year) values from older reports dropped; {changed} differed from the latest report (revisions)"))
    log.append(dict(step="same_report_identical_copies_dropped", rows=n_same_drop, note="same label, same year, same report, same value (table + figure repeat)"))
    log.append(dict(step="same_report_label_collisions_kept", rows=n_coll,
                    note="same label+year in one report with DIFFERENT values (different tables); all kept, flagged collision=True"))
    return out, conf


def load_tidy() -> tuple[pd.DataFrame, pd.DataFrame, list[dict]]:
    df, log = load_raw()
    df = clean(df, log)
    df, conf = resolve_overlaps(df, log)
    cols = ["theme", "dataset", "topic", "criteria", "criteria_norm", "year", "kind", "value", "unit", "report", "page", "table", "is_figure", "collision", "year_raw", "source"]
    return df[cols], conf, log


def write_report(df: pd.DataFrame, conf: pd.DataFrame, log: list[dict]) -> None:
    (OUT / "clean").mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "clean" / "kabil_tidy.csv", index=False, encoding="utf-8")
    conf.to_csv(OUT / "clean" / "conflicts.csv", index=False, encoding="utf-8")
    L = ["# Kabil data - quality report", "", "Generated by `python -m analysis.kabil.clean`.", "", "## Cleaning steps", "",
         "| step | rows | note |", "|---|---:|---|"]
    L += [f"| {r['step']} | {r['rows']} | {r['note']} |" for r in log]
    L += ["", "## Overlapping reports (same series + year in two reports)", ""]
    if len(conf):
        rev = conf[conf["diff"].abs() > 1e-9]
        L += [f"- {len(conf)} overlapping pairs, **{len(rev)} with a different value** (revision); most recent report kept.",
              "- full list: `clean/conflicts.csv`", "", "Largest revisions (kept vs dropped):", "",
              "| dataset | criteria | year | kept (report) | dropped (report) | diff |", "|---|---|---:|---|---|---:|"]
        for _, r in rev.reindex(rev["diff"].abs().sort_values(ascending=False).index).head(15).iterrows():
            L.append(f"| {r.dataset} | {r.criteria[-70:]} | {r.year} | {r.kept_value:g} ({r.kept_report}) | {r.dropped_value:g} ({r.dropped_report}) | {r['diff']:+g} |")
    col = df[df.collision]
    L += ["", "## Same label, same report, different values (kept, flagged `collision`)", "",
          f"{len(col)} rows. Same criteria text appears in two tables of one report with different values (e.g. gas TOTAL by pressure level vs by sector). "
          "Chart code must select the table; they are never merged.", ""]
    L += [f"- {k[0]} | {k[1]}: {v}" for k, v in col.groupby(["dataset", "table"]).size().sort_values(ascending=False).head(10).items()]
    L += ["", "## Rows without a year (excluded from time series)", ""]
    ny = df[df.year.isna()]
    g = ny.groupby(["report", "table"], dropna=False).size().sort_values(ascending=False)
    L += [f"{len(ny)} rows. Largest groups:", ""] + [f"- {k[0]} | {k[1]}: {v}" for k, v in g.head(15).items()]
    L += ["", "## Coverage by theme and kind", "", df.groupby(["theme", "kind"]).size().unstack(fill_value=0).to_markdown(), ""]
    L += ["", "## Caveat - price indices are rebased, not revised", "",
          "The big 'revisions' in `price_indices` are base-year changes (e.g. BT price index 2010 = 177.7 in the 2010 report, 100 in the 2025 report). "
          "Index rows are therefore kept per report (exempt from the keep-latest rule) and each chart uses ONE report at a time.", ""]
    L += ["", "## Not used (and why)", "",
          "- `tables/table_cells.csv` (4,540 rows): every (source, value) pair is already in `master/observations.csv`; raw un-themed copy -> redundant.",
          "- `electrification_rate` rows with no unit (e.g. 79,836 'milieu urbain'): they add up to the total but the table does not say what is counted -> excluded (kind = unknown_unit).",
          "- `electricity_distribution` (19 rows, % of consumption by region) and other undated figures (international price indices, daily load curves): the source cell has no year -> excluded from time series.",
          "- `customer_count.csv`: repeats the electricity customers table for 2008-2010 -> not charted twice.",
          "- `finance/`, `human_resources/`, `unmapped/`: outside the requested scope (electricity, gas, energy, prices, infrastructure) and not charted; the data itself is usable.",
          "- Detailed sector tables for gas (2005, 2010, 2015 'Nombre de clients' / consumption by activity): the year is written inside the label, so only the 2020 sector table was charted.",
          "", "## Genuine revisions between reports", "",
          "After exempting re-based price indices, the overlap rule finds **no overlapping value that differs** between reports: the absolute series (GWh, MW, ktep, customers) were never revised, only re-based indices differ."]
    (OUT / "quality_report.md").write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    df, conf, log = load_tidy()
    write_report(df, conf, log)
    for r in log:
        print(f"{r['step']:32s}{r['rows']:>7}  {r['note']}")
    print("tidy rows:", len(df), "->", OUT)
