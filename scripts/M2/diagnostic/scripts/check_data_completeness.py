r"""python scripts\check_data_completeness.py
Audits every input to the final report. Prints OK / WARN / MISSING per source and, per driver, how many of the
52 anomaly episodes it covers. Run it BEFORE build_attribution.py and build_episode_report.py."""
import json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
P = Path("data/processed"); lines = []
def say(level, msg): lines.append(level); print(f"[{level:7s}] {msg}")

def monthly(name, f, min_months):
    p = P / f
    if not p.exists(): return say("MISSING", f"{name}: {p} not found")
    d = pd.read_csv(p, parse_dates=["month"]); n = len(d)
    say("OK" if n >= min_months else "WARN", f"{name}: {n} months, {d.month.min():%Y-%m} to {d.month.max():%Y-%m}, {d.shape[1]-1} columns")
    return d

print("== Sources")
cl = monthly("Climate (Open-Meteo, 6 locations)", "climate_monthly_index.csv", 400)
if cl is not None and "n_locations" in cl and cl.n_locations.min() < 6: say("WARN", "climate index has months with <6 locations")
ec = monthly("Economic monthly (Brent/gas/coal)", "economic_monthly_index.csv", 500)
if ec is not None:
    for c in ("brent_usd", "gas_europe_usd", "coal_aus_usd"):
        say("OK" if c in ec and ec[c].notna().sum() > 100 else "MISSING", f"  market series {c}: {int(ec[c].notna().sum()) if c in ec else 0} valid months")
ac = monthly("ACLED conflict index", "acled_monthly_index.csv", 120)
an = P / "economic_annual.csv"
say("OK" if an.exists() else "MISSING", f"Economic annual (GDP, inflation, unemployment): {'present' if an.exists() else 'not found'}")
na = Path("data/raw/news/articles.jsonl")
if na.exists():
    src, yrs = {}, {}
    for l in na.open(encoding="utf-8"):
        a = json.loads(l); src[a.get("source")] = src.get(a.get("source"), 0) + 1
        y = (a.get("published") or "")[:4]; yrs[y] = yrs.get(y, 0) + 1
    say("OK" if sum(src.values()) > 10000 else "WARN", f"News store: {sum(src.values())} headlines {src}; years {min(k for k in yrs if k)}-{max(yrs)}")
else: say("MISSING", "News store data/raw/news/articles.jsonl")
for name, f in (("Policy events", "policy_events.csv"), ("Operational events", "operational_events.csv")):
    p = Path("data/reference") / f
    if not p.exists(): say("MISSING", f"{name}: {p} (none reviewed yet)" if "Operational" in name else f"{name}: {p}"); continue
    d = pd.read_csv(p); v = int(d["verified"].astype(str).str.lower().eq("true").sum()) if "verified" in d else 0
    say("OK" if v else "WARN", f"{name}: {len(d)} rows, {v} verified against an official source")

print("\n== Driver coverage of the anomaly episodes")
a = P / "attribution_episodes.csv"
if a.exists():
    e = pd.read_csv(a); n = len(e)
    for col, label in (("weather_stress_z_anomaly", "weather"), ("oil_yoy_abs_z_anomaly", "oil"), ("gas_yoy_abs_z_anomaly", "gas/coal"),
                       ("conflict_surge_z_anomaly", "conflict (ACLED)")):
        k = int(e[col].notna().sum()) if col in e else 0
        say("OK" if k >= 0.8 * n else "WARN" if k else "MISSING", f"{label}: data for {k}/{n} episodes")
    k = int(e.news_check_feasible.sum()); say("OK" if k >= 0.8 * n else "WARN", f"news check feasible: {k}/{n} episodes (year has enough coverage)")
    strong = e[e.severity_tier.astype(str).str.lower().isin(["confirmed", "strong"])]
    ov = Path("data/reference/operational_events.csv")
    cov = 0
    if ov.exists():
        from src.event_analysis.operational_events import load_operational_events, operational_in_window
        ops = load_operational_events(); eps = pd.read_csv(P / "anomaly_episodes.csv", parse_dates=["window_start", "window_end"]).set_index("episode_id")
        cov = sum(bool(operational_in_window(ops, eps.loc[i, "window_start"], eps.loc[i, "window_end"] + pd.offsets.MonthEnd(0), s)) for i, s in zip(strong.episode_id, strong.series))
    say("OK" if cov >= 0.8 * len(strong) else "WARN", f"operational events reviewed for {cov}/{len(strong)} confirmed+strong episodes")
    u = int(e.evidence_level.astype(str).str.startswith("UNEXPLAINED").sum()); say("INFO", f"currently unexplained: {u}/{n} episodes")
else: say("MISSING", "attribution_episodes.csv (run build_attribution.py)")
print("\nSummary:", {k: lines.count(k) for k in ("OK", "WARN", "MISSING")})
