r"""python scripts\build_report.py
Reads data/processed/attribution_*.csv and writes
  scraped_data/news_check_queue.csv  (episodes still needing a news check)
  outputs/anomaly_attribution_report.md"""
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config.paths import SCRAPED_DIR, report_dir

P, OUT = SCRAPED_DIR, report_dir(); OUT.mkdir(parents=True, exist_ok=True)
tests = pd.read_csv(P / "attribution_class_tests.csv")
epi = pd.read_csv(P / "attribution_episodes.csv", parse_dates=["start", "end"])
Q = {"fr": 'Tunisie (électricité OR STEG OR "coupure de courant" OR grève OR manifestation OR canicule)',
     "ar": "تونس (كهرباء OR الستاغ OR انقطاع OR إضراب OR احتجاجات)"}

# every episode where news coverage is thick enough to check (French and Arabic only)
need = epi[epi.news_check_feasible].copy()
rows = []
for r in need.itertuples():
    ws = (r.start - pd.DateOffset(months=2)).date(); we = (r.end + pd.DateOffset(months=1)).date()
    for lang, q in Q.items():
        rows.append({"episode_id": r.episode_id, "series": r.series, "window_start": ws, "window_end": we,
                     "language": lang, "query": q, "reason": r.evidence_level})
pd.DataFrame(rows, columns=["episode_id", "series", "window_start", "window_end",
                            "language", "query", "reason"]).to_csv(P / "news_check_queue.csv", index=False)

def fmt(x): return "" if pd.isna(x) else f"{x:.2f}"
L = ["# Anomaly attribution report (TEI)", "",
     "Evidence aggregation only. 'Consistent with' means a driver was unusual in the same months; it is not proof of cause.", "",
     "## 1. Do the drivers explain the anomalies as a group?", "",
     "Flagged months vs ordinary months of the same calendar month (permutation test, Holm-corrected within each series).", "",
     "Two sets are shown: all anomalies, and only the M2-confirmed or strong ones. The second is a post-hoc subset, so its p-values are not corrected across the two sets.", "",
     "| Series | Subset | Driver | Flagged months | Observed mean | Null mean | p | p (Holm) |", "|---|---|---|---|---|---|---|---|"]
for t in tests.itertuples():
    L.append(f"| {t.series} | {t.subset} | {t.driver} | {t.n_flagged} | {fmt(t.observed_mean)} | {fmt(t.null_mean)} | {fmt(t.p_value)} | {fmt(t.p_holm)} |")
L += ["", "Episodes by M2 severity and evidence:", "", "```", pd.crosstab([epi.series, epi.severity_tier], epi.evidence_level.str.split(";").str[0]).to_string(), "```"]
L += ["", "## 2. Episode evidence", ""]
for s, g in epi.groupby("series"):
    L += [f"### {s} ({len(g)} episodes)", "", g.evidence_level.value_counts().to_string(), ""]
    ch = tests[(tests.series == s) & (tests.subset == "all")].set_index("driver").chance_rate_support
    L.append("Chance rate: ordinary months also reach the 'consistent' threshold in " + ", ".join(f"{d.split('_')[0]} {v:.0%}" for d, v in ch.items()) + " of cases, so a single-driver label on one episode is weak evidence (oil especially).\n")
cons = epi[epi.series == "consommation"].assign(_t=lambda d: d.severity_tier.map({"confirmed": 0, "strong": 1, "moderate": 2, "weak": 3})).sort_values(["_t", "start"])
L += ["### Consumption episodes", "", "| Episode | M2 severity | Direction | max abs STL z | Weather | Oil | Unrest | Evidence | News check |", "|---|---|---|---|---|---|---|---|---|"]
for r in cons.itertuples():
    L.append(f"| {r.episode_id} | {r.severity_tier} | {r.direction} | {fmt(r.max_abs_stl_z)} | {fmt(r.weather_stress_z_anomaly)} | {fmt(r.oil_yoy_abs_z_anomaly)} | {fmt(r.conflict_surge_z_anomaly)} | {r.evidence_level} | {'yes' if r.news_check_feasible else 'no'} |")
L += ["", f"## 3. News check queue", "", f"{len(need)} episodes ({len(rows)} language queries, French and Arabic) are queued in `scraped_data/news_check_queue.csv`.", "",
      "## 4. Limits", "",
      "- Drivers: weather (temperature, seasonally matched), oil (Brent YoY), gas (Pink Sheet, when run), unrest (ACLED events vs trailing 24 months), Ramadan/Eid (share of days, tabular calendar). Tariffs, outages, exchange rate and industrial activity are NOT yet covered; gas price appears only after the Pink Sheet run.",
      "- Seasonal statistics use the full sample (retrospective characterisation, not forecasting).",
      "- ACLED starts in 2013 and Media Cloud coverage is thin before 2013, so earlier episodes have fewer drivers.",
      "- Policy, law and regime events come from a short hand-maintained reference list (data/models_input/m2/diagnostic/policy_events.csv, all rows unverified) and from tagged headlines. They are shown in the dossiers but not tested statistically; a fuller dated list (e.g. from JORT) is needed for that.",
      "- News is a ranked sample: Google News returns at most 100 headlines per query and month (almost every query hit that cap) and Media Cloud at most 100 stories. A missing headline does not mean nothing happened.",
      "- COVID months (2020-03 to 2020-06) are flagged as confounded, never attributed.", ""]
(OUT / "anomaly_attribution_report.md").write_text("\n".join(L), encoding="utf-8")
print("episodes needing news check:", len(need)); print("\n".join(L[:14]))
