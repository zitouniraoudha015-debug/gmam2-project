"""Builds the 5 website charts (JSON, one schema for all) + a preview PNG.
Usage: python analysis/build_charts.py <outputs_dir>
Reads  features_monthly.csv and features_annual.csv  (made by build_features.py).
Writes <outputs_dir>/charts/<id>.json, charts/index.json and dashboard_charts.png"""
import sys, json, pathlib, calendar, textwrap, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import matplotlib.dates as mdates

OUT = pathlib.Path(sys.argv[1]); CH = OUT / "charts"; CH.mkdir(parents=True, exist_ok=True)
m = pd.read_csv(OUT / "features_monthly.csv"); a = pd.read_csv(OUT / "features_annual.csv")
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
BLUE, ORANGE, RED, GREY, PURPLE, GREEN = "#2a6f97", "#e76f51", "#b23a48", "#8d99ae", "#7a5195", "#2a9d8f"   # orange ALWAYS = summer

def clean(vs, nd=3): return [None if pd.isna(v) else round(float(v), nd) for v in vs]
def first_valid(s): s = s.dropna(); return s.iloc[0], int(a.loc[s.index[0], "year"])
def save(chart):
    (CH / f"{chart['id']}.json").write_text(json.dumps(chart, indent=1, ensure_ascii=False, allow_nan=False), encoding="utf-8")

# ---------------------------------------------------------------- prepare
m["date"] = pd.PeriodIndex(m.month, freq="M").to_timestamp()
m["cdd_per_day"] = m.cdd24 / m.days_in_month
last_month = m.month.iloc[-1]
runs, start = [], None                                     # contiguous Jun-Sep runs -> shaded bands
for i, r in m.iterrows():
    if r.is_summer == 1 and start is None: start = r.month
    if r.is_summer == 0 and start is not None: runs.append((start, m.month.iloc[i - 1])); start = None
if start is not None: runs.append((start, last_month))
corr = np.corrcoef(m.cdd_per_day, m.demand_per_day_gwh)[0, 1]
si = m.groupby("m").seasonal_index.agg(["mean", "min", "max"]).reindex(range(1, 13))
ja = (si.loc[[7, 8], "mean"].mean() - 1) * 100; low_m = int(si["mean"].idxmin()); low_pct = (1 - si.loc[low_m, "mean"]) * 100
a = a.sort_values("year").reset_index(drop=True); y0, y1 = int(a.year.iloc[0]), int(a.year.iloc[-1])
pk0, pk1 = a.peak_mw.iloc[0], a.peak_mw.iloc[-1]; g_ratio = a.generation_gwh.iloc[-1] / a.generation_gwh.iloc[0]
lf0, lf1 = a.load_factor_pct.iloc[0], a.load_factor_pct.iloc[-1]
gas0, gas0y = first_valid(a.gas_share_pct); ren0, ren0y = first_valid(a.renewable_share_pct)
gas1, ren1 = a.gas_share_pct.dropna().iloc[-1], a.renewable_share_pct.dropna().iloc[-1]

# ---------------------------------------------------------------- JSON charts
charts = []
charts.append(dict(id="demand_monthly", type="line", section="Demand",
    title="Monthly electricity demand",
    takeaway=f"Demand rises every summer along with the cooling degrees (correlation {corr:.2f}); it ranges from {m.demand_per_day_gwh.min():.0f} to {m.demand_per_day_gwh.max():.0f} GWh/day.",
    x=dict(label="Month", unit="date", values=list(m.month)),
    series=[dict(name="Demand", unit="GWh/day", axis="left", group="demand", values=clean(m.demand_per_day_gwh, 2)),
            dict(name="Cooling degrees (above 24 °C)", unit="°C/day", axis="right", group="weather", values=clean(m.cdd_per_day, 2))],
    bands=[dict(**{"from": s_, "to": e_}, label="Jun–Sep", group="summer") for s_, e_ in runs],
    annotations=[], source="Ember (monthly demand), national weather from the 24 governorates (Sarra's data)",
    caveats=[f"{last_month[:4]} covers months up to {last_month} only.", "Temperature is a simple average of 24 governorates, not population-weighted.", "The most recent months may be provisional (Ember)."]))
charts.append(dict(id="seasonal_index", type="bar", section="Demand",
    title="Which months are high-demand?",
    takeaway=f"July–August demand is ~{ja:.0f}% above the yearly average; {calendar.month_name[low_m]} is the lowest month, ~{low_pct:.0f}% below.",
    x=dict(label="Month", unit="month", values=MONTHS),
    series=[dict(name="Seasonal index (1.00 = yearly average)", unit="ratio", group="demand", values=clean(si["mean"]),
                 groups=["summer" if k in (6, 7, 8, 9) else "off_season" for k in range(1, 13)])],
    range=dict(label="Lowest and highest year", lower=clean(si["min"]), upper=clean(si["max"])),
    annotations=[], source="Ember monthly demand",
    caveats=["Average of complete years only (2020–2025); partial years are excluded.", "Demand per day is used so that 28-day and 31-day months are comparable."]))
charts.append(dict(id="peak_demand_annual", type="line", section="Peak",
    title="Annual peak electricity demand",
    takeaway=f"The peak rose from {pk0:,.0f} MW in {y0} to {pk1:,.0f} MW in {y1} (×{pk1/pk0:.1f}).",
    x=dict(label="Year", unit="year", values=[int(v) for v in a.year]),
    series=[dict(name="Peak demand", unit="MW", group="peak", values=clean(a.peak_mw, 0))],
    annotations=[dict(x=y0, y=round(float(pk0)), text=f"{pk0:,.0f} MW"), dict(x=y1, y=round(float(pk1)), text=f"{pk1:,.0f} MW")],
    source="STEG annual reports", caveats=["Yearly maximum of the national peak power; one value per year."]))
charts.append(dict(id="load_factor", type="line", section="Peak",
    title="Load factor of the network",
    takeaway=f"Load factor fell from {lf0:.0f}% to {lf1:.0f}%: the peak grew ×{pk1/pk0:.1f} while the energy grew only ×{g_ratio:.1f}.",
    x=dict(label="Year", unit="year", values=[int(v) for v in a.year]),
    series=[dict(name="Load factor", unit="%", group="peak", values=clean(a.load_factor_pct, 1))],
    annotations=[dict(x=y0, y=round(float(lf0), 1), text=f"{lf0:.0f}%"), dict(x=y1, y=round(float(lf1), 1), text=f"{lf1:.0f}%")],
    source="STEG (peak) and Ember (generation)", caveats=["Load factor = energy generated ÷ (peak power × 8,760 h). A lower value means a more 'peaky' demand."]))
charts.append(dict(id="generation_mix_share", type="line", section="Supply",
    title="Gas and renewables in electricity generation",
    takeaway=f"Gas supplies {gas1:.0f}% of the electricity in {y1} (was {gas0:.0f}% in {gas0y}); renewables reach {ren1:.0f}% (was {ren0:.0f}% in {ren0y}).",
    x=dict(label="Year", unit="year", values=[int(v) for v in a.year]),
    series=[dict(name="Gas", unit="% of generation", group="gas", values=clean(a.gas_share_pct, 1)),
            dict(name="Renewables", unit="% of generation", group="renewables", values=clean(a.renewable_share_pct, 1))],
    annotations=[], source="Ember (Sarra's electricity_mix)",
    caveats=["Shares of total generation. Renewables = hydro, solar, wind, bioenergy and other renewables.", f"{y1} may be provisional."]))
for c in charts: save(c)
(CH / "index.json").write_text(json.dumps([dict(id=c["id"], file=f"{c['id']}.json", title=c["title"], type=c["type"], section=c["section"]) for c in charts], indent=1), encoding="utf-8")

# ---------------------------------------------------------------- preview PNG
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": .25})
fig = plt.figure(figsize=(17, 9.5)); gs = fig.add_gridspec(2, 3, hspace=.62, wspace=.28)
def head(ax, c, width=62):
    txt = textwrap.fill(c["takeaway"], width); n = txt.count("\n") + 1
    ax.set_title(c["title"], fontweight="bold", loc="left", fontsize=11, pad=12 + 11.5 * n)
    ax.text(0, 1.02, txt, transform=ax.transAxes, fontsize=8.5, color="#444", va="bottom")
byid = {c["id"]: c for c in charts}
# 1 monthly demand
ax = fig.add_subplot(gs[0, :2]); head(ax, byid["demand_monthly"], 125)
for s_, e_ in runs: ax.axvspan(pd.Period(s_, "M").start_time, pd.Period(e_, "M").end_time, color=ORANGE, alpha=.13, lw=0)
l1, = ax.plot(m.date, m.demand_per_day_gwh, color=BLUE, lw=2, label="Demand (GWh/day, left)")
ax.set_ylabel("GWh/day"); ax.xaxis.set_major_locator(mdates.YearLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax2 = ax.twinx(); ax2.spines["right"].set_visible(True); ax2.grid(False)
l2, = ax2.plot(m.date, m.cdd_per_day, color=ORANGE, lw=1.2, alpha=.8, label="Cooling degrees (°C/day, right)"); ax2.set_ylabel("°C above 24 °C, per day")
ax.legend(handles=[l1, l2, plt.Rectangle((0, 0), 1, 1, color=ORANGE, alpha=.13, label="Jun–Sep")], frameon=False, loc="upper left", ncol=3, fontsize=8)
# 2 seasonal index
ax = fig.add_subplot(gs[0, 2]); head(ax, byid["seasonal_index"])
cols = [ORANGE if k in (6, 7, 8, 9) else BLUE for k in range(1, 13)]
ax.bar(MONTHS, si["mean"], color=cols, yerr=[si["mean"] - si["min"], si["max"] - si["mean"]], error_kw=dict(lw=1, capsize=2, ecolor="#555"))
ax.axhline(1, color="k", lw=.8); ax.set_ylim(0.6, None); ax.set_ylabel("Demand ÷ yearly average"); ax.tick_params(axis="x", labelsize=8, rotation=45)
# 3-5 annual lines
def annual(ax, c, series, ylim=None):
    head(ax, c)
    for (col, color, lab) in series: ax.plot(a.year, a[col], color=color, marker="o", ms=3, label=lab)
    for k, an in enumerate(c["annotations"]): ax.annotate(an["text"], (an["x"], an["y"]), textcoords="offset points", xytext=(4 if k == 0 else -4, 8), ha="left" if k == 0 else "right", fontsize=8.5, fontweight="bold")
    if ylim: ax.set_ylim(*ylim)
    ax.set_xlabel("Year")
ax = fig.add_subplot(gs[1, 0]); annual(ax, byid["peak_demand_annual"], [("peak_mw", BLUE, "Peak")], (0, a.peak_mw.max() * 1.15)); ax.set_ylabel("MW")
ax = fig.add_subplot(gs[1, 1]); annual(ax, byid["load_factor"], [("load_factor_pct", RED, "Load factor")], (np.floor(a.load_factor_pct.min() / 10) * 10 - 10, np.ceil(a.load_factor_pct.max() / 10) * 10 + 5)); ax.set_ylabel("%")
ax = fig.add_subplot(gs[1, 2]); annual(ax, byid["generation_mix_share"], [("gas_share_pct", PURPLE, "Gas"), ("renewable_share_pct", GREEN, "Renewables")], (0, 100)); ax.set_ylabel("% of generation"); ax.legend(frameon=False, fontsize=8, loc="center right")
fig.suptitle("Tunisia electricity: demand, peak and supply", fontsize=14, fontweight="bold", y=0.995)
fig.text(0.01, 0.005, "Sources: Ember, STEG annual reports, Open-Meteo/NASA weather. No reconstructed or modelled series is used in these charts.", fontsize=8, color="#555")
fig.savefig(OUT / "dashboard_charts.png", dpi=140, bbox_inches="tight")
print("charts written:", ", ".join(c["id"] for c in charts), "->", CH)
for c in charts: print(" -", c["id"], "|", c["takeaway"])
