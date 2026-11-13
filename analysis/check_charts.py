"""Automatic checks on the outputs. From the repo root:  python analysis/check_charts.py"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
OUT, DATA = HERE / "outputs", HERE.parent / "data"
results = []
def check(name, ok, detail=""):
    results.append(ok); print(("PASS  " if ok else "FAIL  ") + name + (f"  [{detail}]" if detail else ""))

# 1. files exist
need = ["features_monthly.csv", "features_annual.csv"]
for f in need: check(f"file exists: {f}", (OUT / f).exists())
if not all(results): sys.exit(1)

m = pd.read_csv(OUT / "features_monthly.csv"); a = pd.read_csv(OUT / "features_annual.csv").set_index("year")
# 3. table integrity
pm = pd.PeriodIndex(m.month, freq="M")
check("monthly: >= 72 unique months, no gaps", len(m) >= 72 and m.month.is_unique and (np.diff(pm.asi8) == 1).all(), f"{len(m)} months {m.month.iloc[0]} -> {m.month.iloc[-1]}")
check("monthly: weather covers every day of every month", (m.n_days == m.days_in_month).all())
check("annual: years 2000-2025", list(a.index) == list(range(2000, 2026)))
check("annual: no duplicated years", a.index.is_unique)

cy = m.groupby(m.month.str[:4]).seasonal_index.agg(["count", "mean"])
full = cy[cy["count"] == 12]
check("seasonal index averages 1.00 in each complete year", len(full) >= 5 and (full["mean"] - 1).abs().lt(1e-9).all(), f"{len(full)} complete years")
# 4. physical sanity ranges
check("demand per day between 30 and 100 GWh", m.demand_per_day_gwh.between(30, 100).all(), f"{m.demand_per_day_gwh.min():.1f}-{m.demand_per_day_gwh.max():.1f}")
check("load factor between 30% and 90%", a.load_factor_pct.between(30, 90).all(), f"{a.load_factor_pct.min():.0f}-{a.load_factor_pct.max():.0f}")
check("peak demand increasing overall (2025 > 2000 x 2)", a.peak_mw[2025] > 2 * a.peak_mw[2000])

# 5. the demand-cooling relation (regression test: breaks if inputs change a lot)
cdd = m.cdd24 / m.days_in_month
slope, _ = np.polyfit(cdd, m.demand_per_day_gwh, 1); r2 = np.corrcoef(cdd, m.demand_per_day_gwh)[0, 1] ** 2
check("demand vs cooling: slope 3-7 GWh/day per degree", 3 <= slope <= 7, f"{slope:.2f}")
check("demand vs cooling: R2 > 0.8", r2 > 0.8, f"{r2:.2f}")

# 6. independent cross-check with the raw Ember file (different path than the one used to build)
e = pd.read_csv(DATA / "dhia/ember/master/observations.csv")
tot = e[(e.indicator_id == "ember_generation_twh") & (e.category == "Total generation") & (e.year == 2023)].value
if len(tot): check("generation 2023 matches raw Ember within 1%", abs(a.generation_gwh[2023] / (tot.iloc[0] * 1000) - 1) < 0.01,
                   f"{a.generation_gwh[2023]:.0f} GWh vs {tot.iloc[0] * 1000:.0f}")
# 7. website charts (new schema, outputs/charts/)
CH = OUT / "charts"
ids = ["demand_monthly", "seasonal_index", "peak_demand_annual", "load_factor", "generation_mix_share"]
for cid in ids: check(f"charts/{cid}.json exists", (CH / f"{cid}.json").exists())
check("charts/index.json lists the 5 charts", (CH / "index.json").exists() and sorted(i["id"] for i in json.loads((CH / "index.json").read_text())) == sorted(ids))
if all((CH / f"{cid}.json").exists() for cid in ids):
    C = {}
    for cid in ids:
        text = (CH / f"{cid}.json").read_text(encoding="utf-8"); c = json.loads(text); C[cid] = c
        ok = all(k in c for k in ("id", "type", "title", "takeaway", "x", "series", "source", "caveats")) and bool(c["takeaway"]) and bool(c["caveats"])
        ok = ok and all(len(s_["values"]) == len(c["x"]["values"]) for s_ in c["series"]) and "NaN" not in text
        check(f"charts/{cid}.json: schema, equal lengths, no NaN, takeaway", ok, f"{len(c['x']['values'])} points")
    sv = C["seasonal_index"]["series"][0]["values"]
    check("seasonal index: 12 months, July-August above 1.1, no empty month", len(sv) == 12 and None not in sv and min(sv[6], sv[7]) > 1.1, f"Jul {sv[6]}, Aug {sv[7]}")
    gas, ren = C["generation_mix_share"]["series"][0]["values"], C["generation_mix_share"]["series"][1]["values"]
    check("generation mix: shares between 0 and 100 and gas + renewables <= 100", all(0 <= v <= 100 for v in gas + ren if v is not None) and all((g or 0) + (r_ or 0) <= 100.5 for g, r_ in zip(gas, ren)))
    check("demand_monthly: Jun-Sep shaded bands present", len(C["demand_monthly"]["bands"]) >= 6, f"{len(C['demand_monthly']['bands'])} bands")
png2 = OUT / "dashboard_charts.png"
check("dashboard_charts.png exists and is not older than the data", png2.exists() and png2.stat().st_mtime >= (OUT / "features_monthly.csv").stat().st_mtime - 2)

print(f"\n{sum(results)}/{len(results)} checks passed")
sys.exit(0 if all(results) else 1)
