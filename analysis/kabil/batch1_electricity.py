"""Batch 1 - electricity: sales, customers, generation, capacity, peak.   python -m analysis.kabil.batch1_electricity"""
from __future__ import annotations
import re, warnings
import numpy as np, pandas as pd
from . import series as S, render as R
warnings.filterwarnings("ignore")
YEAR = dict(label="Year", unit="year")
GWH = "GWh"
SRC = "STEG annual reports 2005-2025 (data/kabil)"
NEWCAP = "Installed capacity changes definition between reports: 2002-2015 tables are 'puissances installees brutes' (gross), the 2019-2020 table is 'installees nettes' (net) and 2024-2025 is 'puissance installee'. The series is therefore not strictly comparable across 2015 -> 2019 (e.g. STEG steam plants 1,040 -> 660 MW); compare within each window. Peak demand has no such break."
CAVEAT_GAPS = "Each STEG report covers only a few years, so some years are missing (gaps are not interpolated)."
ENTRIES, SERIES_USED = [], {}


def add(spec): ENTRIES.append(R.emit(spec, batch="1-electricity")); print(" ", spec["id"], "|", spec["takeaway"][:110])


def frame(**kw) -> pd.DataFrame: return pd.concat(kw.values(), axis=1, keys=kw.keys())


def other_fold(labels, values, keep=5, unit=""):
    """Largest `keep` slices + 'Other' (donut rule: <= 6 slices)."""
    order = np.argsort(values)[::-1]; L = [labels[i] for i in order]; V = [values[i] for i in order]
    if len(L) > keep + 1: L, V = L[:keep] + ["Other"], V[:keep] + [sum(V[keep:])]
    return L, V


# ---------------------------------------------------------------- base series
tot = S.pull("total", "electricity_sales$", r"^Electricity sales$|Electricity sales — (TOTAL|TOTAL GENERAL|VENTES — TOTAL)\b", GWH, exclude="HT-MT")
bt = S.pull("BT", "electricity_sales_bt", ".", GWH)
mt = S.pull("MT", "electricity_sales_mt|electricity_sales$", r"Electricity sales, medium voltage — (Sales|Moyenne tension|Electricity Sales)$|Electricity sales — (Moyenne Tension|TENSION — Moyenne Tension.*|VENTES — Moyenne tension.*)$", GWH)
ht = S.pull("HT", "electricity_sales_ht|electricity_sales$", r"Electricity sales, high voltage — (Sales|Ventes haute tension)$|Electricity sales — (Haute Tension|TENSION — Haute Tension.*|VENTES — Haute Tension.*)$", GWH)
tot = tot.combine_first(S.pull("tot2", "^sales$", r"^Energy sales — TOTAL GENERAL$", GWH))
ext = S.pull("ext", "electricity_sales$", "Ventes Externes", GWH)
frd = S.pull("fraud", "electricity_sales$", r"Fraudes|Autres \(fraudes\)", GWH)
v = frame(BT=bt, MT=mt, HT=ht).sort_index()
domestic = v.sum(axis=1, min_count=3)
yrs_all = list(range(2000, 2026))

# 1 total sales: published total vs BT+MT+HT
yy = [y for y in yrs_all if y in domestic.dropna().index]
g = (domestic.loc[2025] / domestic.loc[2000]) ** (1 / 25) - 1
add(R.make_spec("sales_total_trend", "line", "Sales", "Electricity sales, 2000-2025",
    f"Domestic sales (BT+MT+HT) grew from {domestic.loc[2000]:,.0f} to {domestic.loc[2025]:,.0f} GWh, +{g*100:.1f}% a year; the published total (incl. exports and fraud adjustments) exists for 2000-2015, 2019-2020 and 2024-2025 only.",
    dict(YEAR, values=yrs_all),
    [dict(name="Published total", unit=GWH, values=[tot.get(y) for y in yrs_all]),
     dict(name="BT+MT+HT (domestic)", unit=GWH, values=[domestic.get(y) for y in yrs_all])],
    SRC, [CAVEAT_GAPS, "BT+MT+HT misses exports (GECOL) and fraud/pro-rata adjustments: it is within -0.6%/+0.9% of the published total in 2000-2015 (mean +0.23%), 2.5-4.8% below it in 2019-2020 and 2.4-2.7% below it in 2024-2025 (fraud/pro-rata adjustments of 426-477 GWh).",
          "MT is missing for 2011-2012, so BT+MT+HT is not computed for those years."]))

# 2 sales by voltage, stacked (complete years only)
full = v.dropna().index.tolist()
add(R.make_spec("sales_by_voltage_stacked", "stacked_bar", "Sales", "Sales by voltage level (BT / MT / HT)",
    f"Low voltage (households) went from {v.BT.loc[2000]/domestic.loc[2000]*100:.0f}% to {v.BT.loc[2025]/domestic.loc[2025]*100:.0f}% of domestic sales; medium voltage is now {v.MT.loc[2025]/domestic.loc[2025]*100:.0f}%, high voltage {v.HT.loc[2025]/domestic.loc[2025]*100:.0f}%.",
    dict(YEAR, values=full), [dict(name=k, unit=GWH, values=v.loc[full, k].tolist()) for k in ["BT", "MT", "HT"]],
    SRC, ["2011 and 2012 are left out because MT sales are not in the data.", "BT = low voltage, MT = medium voltage, HT = high voltage."]))

# 3 voltage shares trend 100%
sh = v.loc[full].div(v.loc[full].sum(axis=1), axis=0) * 100
add(R.make_spec("sales_voltage_share_trend", "stacked_area", "Sales", "Share of sales by voltage level",
    f"BT share rose {sh.BT.iloc[0]:.0f}% -> {sh.BT.iloc[-1]:.0f}%, HT share fell {sh.HT.iloc[0]:.0f}% -> {sh.HT.iloc[-1]:.0f}% ({full[0]}-{full[-1]}).",
    dict(YEAR, values=full), [dict(name=k, unit="% of domestic sales", values=sh[k].round(2).tolist()) for k in ["BT", "MT", "HT"]],
    SRC, ["Shares of BT+MT+HT only (exports excluded). 2011-2012 omitted (no MT).", "The area is drawn straight between available years."], percent=True))

# 4 donut sales by voltage 2025
y25 = v.loc[2025]
add(R.make_spec("sales_voltage_donut_2025", "donut", "Sales", "Sales by voltage level, 2025",
    f"Low voltage takes {y25.BT/y25.sum()*100:.0f}% of the {y25.sum():,.0f} GWh sold, medium voltage {y25.MT/y25.sum()*100:.0f}%, high voltage {y25.HT/y25.sum()*100:.0f}%.",
    dict(label="Voltage level", unit="category", values=["BT (low)", "MT (medium)", "HT (high)"]),
    [dict(name="Sales 2025", unit=GWH, values=y25[["BT", "MT", "HT"]].tolist())], SRC, ["Domestic network sales only."], year=2025))

# 5 sales by sector - the HT and MT files both carry the "HT+MT sales by sector" table (2020: HT 1178 + MT 6359 = 7537 = sum of sectors)
SECT = {"Textile & clothing": r"Industries du textile.*", "Building materials": r"Industries des matériaux.*", "Food & tobacco": r"Industries alimentaires.*",
        "Chemicals & oil": r"Industries chimiques.*", "Basic metals": r"Industries métallurgiques.*", "Extractive industries": r"Industries extractives",
        "Paper & publishing": r"Industries du papier.*", "Misc. industry": r"Industries diverses", "Services": r"Services", "Tourism": r"Tourisme",
        "Transport & comms": r"Transport.*", "Agriculture / pumping": r"Pompage agricole|Agriculture", "Water pumping": r"Pompage ?\( ?eaux.*"}
sec = {}
for k, pat in SECT.items():
    sec[k] = S.pull(k, "electricity_sales_ht|electricity_sales_mt", "Electricity sales, (high|medium) voltage", GWH, leaf=pat, exclude="SOUS|Var")
sec = pd.DataFrame(sec).sort_index(); sec = sec[sec.notna().sum(axis=1) >= 8]
yr_s = int(sec.index.max()); sv = sec.loc[yr_s].dropna()
L, V = other_fold(sv.index.tolist(), sv.values.tolist(), keep=5)
SECT_CAV = ["'Sales by sector' is the table 'HT-MT sales by sector': it covers high AND medium voltage together (checked: 2020 HT 1,178 + MT 6,359 = 7,537 GWh = sum of sectors).",
            "Years available: 2008-2010, 2014-2015, 2019-2020."]
add(R.make_spec("sector_donut", "donut", "Sales", f"HT+MT sales by sector, {yr_s}",
    f"{L[0]} leads industrial and services consumption with {V[0]/sum(V)*100:.0f}% of {sum(V):,.0f} GWh; the next is {L[1]} ({V[1]/sum(V)*100:.0f}%).",
    dict(label="Sector", unit="category", values=L), [dict(name=f"HT+MT sales {yr_s}", unit=GWH, values=V)], SRC,
    SECT_CAV + ["Sectors beyond the top five are grouped under Other."], year=yr_s))
add(R.make_spec("sector_ranked_bar", "hbar", "Sales", f"HT+MT sales by sector, ranked ({yr_s})",
    f"{sv.idxmax()} is the largest consumer ({sv.max():,.0f} GWh); {sv.idxmin()} the smallest ({sv.min():,.0f} GWh).",
    dict(label="Sector", unit="category", values=sv.index.tolist()), [dict(name=f"HT+MT sales {yr_s}", unit=GWH, values=sv.values.tolist())], SRC, SECT_CAV))
top5 = sv.nlargest(5).index.tolist(); yb = [y for y in [2008, 2010, 2015, 2020] if y in sec.index]
add(R.make_spec("sector_years_bar", "bar", "Sales", "Top 5 sectors: 2008, 2010, 2015, 2020",
    f"{top5[0]} went from {sec.loc[yb[0], top5[0]]:,.0f} GWh in {yb[0]} to {sec.loc[yb[-1], top5[0]]:,.0f} GWh in {yb[-1]}.",
    dict(label="Sector", unit="category", values=top5), [dict(name=str(y), unit=GWH, values=sec.loc[y, top5].tolist()) for y in yb], SRC, SECT_CAV))
add(R.make_spec("sector_heatmap", "heatmap", "Sales", "HT+MT sales by sector and year",
    f"Heatmap of GWh for {len(sec.columns)} sectors over {len(sec)} reported years; darker = more energy.",
    dict(YEAR, values=sec.index.tolist()), [dict(name="Sales", unit=GWH, values=[sec[c].tolist() for c in sec.columns])], SRC, SECT_CAV,
    y=dict(label="Sector", values=sec.columns.tolist()), scale="sequential"))

# 7 customers
cb = S.pull("BT customers", "electricity_customers", r"Electricity customers — (Basse Tension|Tension — Basse tension)$", "customers").combine_first(
    S.pull("BT customers", "electricity_customers", r"Electricity customers — (Low-voltage customers|Customers)$", "customers"))
cm = S.pull("MT customers", "electricity_customers", r"Electricity customers — (Moyenne Tension|Tension — Moyenne tension)$", "customers")
ch = S.pull("HT customers", "electricity_customers", r"Electricity customers — (Haute Tension|Tension — Haute tension)$", "customers")
c25 = [cb.loc[2025], cm.loc[2025], ch.loc[2025]]
add(R.make_spec("customers_voltage_donut_2025", "donut", "Customers", "Electricity customers by voltage level, 2025",
    f"{cb.loc[2025]/sum(c25)*100:.1f}% of the {sum(c25):,.0f} customers are low-voltage; only {int(cm.loc[2025]):,} are on medium and {int(ch.loc[2025])} on high voltage.",
    dict(label="Voltage level", unit="category", values=["BT (low)", "MT (medium)", "HT (high)"]),
    [dict(name="Customers 2025", unit="customers", values=c25)], SRC, ["The BT slice dominates; MT and HT slices are almost invisible (see the MT/HT bar chart)."], year=2025))
yy = sorted(set(cm.index) & set(ch.index))
add(R.make_spec("customers_mt_ht_bar", "bar", "Customers", "Medium- and high-voltage customers",
    f"MT customers grew from {int(cm.iloc[0]):,} ({cm.index[0]}) to {int(cm.iloc[-1]):,} ({cm.index[-1]}); HT from {int(ch.iloc[0])} to {int(ch.iloc[-1])}.",
    dict(YEAR, values=yy), [dict(name="MT customers", unit="customers", values=cm.loc[yy].tolist())], SRC, [CAVEAT_GAPS, "HT customers (21-24) are too few to show on this scale; see JSON."]))
yc = list(range(2000, 2026))
add(R.make_spec("customers_bt_trend", "line", "Customers", "Low-voltage customers, 2000-2025",
    f"BT customers rose from {cb.loc[2000]/1e6:.2f} to {cb.loc[2025]/1e6:.2f} million (+{(cb.loc[2025]/cb.loc[2000]-1)*100:.0f}%).",
    dict(YEAR, values=yc), [dict(name="BT customers", unit="customers", values=[cb.get(y) for y in yc])], SRC,
    ["Labelled 'Low-voltage customers' / 'Customers' in the reports; values for 2000-2015 were given in millions and converted."]))
spc = (bt / cb * 1e6).dropna()   # GWh / customers -> kWh per customer
add(R.make_spec("bt_sales_per_customer", "line", "Customers", "Low-voltage sales per customer",
    f"Average BT consumption went from {spc.iloc[0]:,.0f} kWh/customer in {spc.index[0]} to {spc.iloc[-1]:,.0f} kWh in {spc.index[-1]}.",
    dict(YEAR, values=spc.index.tolist()), [dict(name="kWh per BT customer", unit="kWh/customer", values=spc.values.tolist())], SRC,
    ["BT sales (GWh) divided by BT customers; customers in 2000-2015 are rounded to 10,000."], zero=False))

# 8 peak & capacity
pk = S.pull("peak", "electricity_peak_demand", r"Electricity peak demand — (Peak Power|Pointe électricité|Puissance maximale de pointe|PUISSANCE — Puissance maximale de pointe \(MW\).*)$", "MW")
cap = S.pull("cap", "installed_capacity", r"Installed capacity — PUISSANCE (NATIONALE|GLOBALE) — Total$", "MW")
yp = list(range(2000, 2026))
add(R.make_spec("peak_vs_capacity", "line", "Supply", "Peak demand vs installed capacity",
    f"Peak demand rose from {pk.loc[2000]:,.0f} MW (2000) to {pk.loc[2025]:,.0f} MW (2025); installed capacity reached {cap.iloc[-1]:,.0f} MW in {cap.index[-1]}.",
    dict(YEAR, values=yp), [dict(name="Peak demand", unit="MW", values=[pk.get(y) for y in yp]), dict(name="Installed capacity", unit="MW", values=[cap.get(y) for y in yp])],
    SRC, [CAVEAT_GAPS, NEWCAP]))
ya = sorted(set(pk.index) & set(cap.index))
rm = ((cap.loc[ya] / pk.loc[ya] - 1) * 100)
add(R.make_spec("reserve_margin", "bar", "Supply", "Capacity reserve margin over the peak",
    f"Installed capacity exceeded the peak by {rm.iloc[0]:.0f}% in {ya[0]} and {rm.iloc[-1]:.0f}% in {ya[-1]}.",
    dict(YEAR, values=ya), [dict(name="(capacity - peak) / peak", unit="%", values=rm.round(1).tolist())], SRC, [CAVEAT_GAPS, NEWCAP]))

# 9 capacity by type (STEG) over time
CAPT = {"Combined cycle": r"(S T E G|STEG) — Cycles? Combinés?", "Steam": r"(S T E G|STEG) — (Thermique Vapeur|Turbines à Vapeur)",
        "Gas turbines": r"(S T E G|STEG) — (Turbines à Gaz|Turbines à Combustion)", "Hydro": r"(S T E G|STEG) — Hydraulique",
        "Wind": r"(S T E G|STEG) — Eolienne", "Solar PV": r"STEG — Solaire"}
capt = pd.DataFrame({k: S.pull(k, "installed_capacity", "^Installed capacity — " + p, "MW", exclude="IPP|HORS|TOTAL") for k, p in CAPT.items()}).sort_index()
cy = capt.dropna(thresh=4).index.tolist()
add(R.make_spec("capacity_by_type_stacked", "stacked_bar", "Supply", "STEG installed capacity by plant type",
    f"STEG-owned capacity grew from {capt.loc[cy[0]].sum():,.0f} MW ({cy[0]}) to {capt.loc[cy[-1]].sum():,.0f} MW ({cy[-1]}), with combined-cycle plants rising from {capt.loc[cy[0], 'Combined cycle']:,.0f} to {capt.loc[cy[-1], 'Combined cycle']:,.0f} MW; solar PV appears from 2019.",
    dict(YEAR, values=cy), [dict(name=k, unit="MW", values=capt.loc[cy, k].fillna(0).tolist()) for k in capt.columns], SRC,
    [CAVEAT_GAPS, "STEG plants only: independent producers (IPP) and private renewable plants are excluded.", NEWCAP]))
c25v = capt.loc[2025].dropna()
add(R.make_spec("capacity_mix_donut_2025", "donut", "Supply", "STEG installed capacity by plant type, 2025",
    f"{c25v.idxmax()} is {c25v.max()/c25v.sum()*100:.0f}% of the {c25v.sum():,.0f} MW owned by STEG; renewables (wind, hydro, solar) are {c25v[[k for k in ['Wind','Hydro','Solar PV'] if k in c25v]].sum()/c25v.sum()*100:.0f}%.",
    dict(label="Plant type", unit="category", values=c25v.index.tolist()), [dict(name="Capacity 2025", unit="MW", values=c25v.values.tolist())], SRC,
    ["STEG plants only (IPP and other producers excluded)."], year=2025))

# 10 generation by equipment
GEN = {"Combined cycle": r"Cycles? Combinés?", "Steam": r"Thermique vapeur|Turbines à vapeur", "Gas turbines": r"Turbines à (Gaz|combustion)",
       "Hydro": r"Hydraulique", "Wind": r"Eolien(ne)?", "Solar": r"Photovoltaïque|Solaire photovoltaïque|IPP solaire", "IPP / CPC (other producers)": r"IPP Radès\+SEEB|CPC Radès.*"}
gen = pd.DataFrame({k: S.pull(k, "electricity_generation", "^Electricity generation", GWH, leaf=p, exclude="ktep") for k, p in GEN.items()}).sort_index()
gy = [y for y in gen.index if gen.loc[y].notna().sum() >= 3]
add(R.make_spec("generation_by_equipment_stacked", "stacked_bar", "Supply", "Electricity generation by equipment type",
    f"Generation from combined-cycle plants dominates; solar appears from {gen.Solar.dropna().index.min()} and reaches {gen.Solar.dropna().iloc[-1]:,.0f} GWh in {gen.Solar.dropna().index.max()}.",
    dict(YEAR, values=gy), [dict(name=k, unit=GWH, values=gen.loc[gy, k].fillna(0).tolist()) for k in gen.columns], SRC,
    [CAVEAT_GAPS, "Equipment categories were renamed across reports (e.g. 'Turbines à gaz' -> 'Turbines à combustion') and are grouped here.", "Coverage of independent producers (IPP) differs between reports, so the jump between 2020 and 2024 partly reflects reporting scope, not only production."]))
y_g = 2025; g25 = gen.loc[y_g].dropna()
add(R.make_spec("generation_mix_donut_2025", "donut", "Supply", "Electricity generation mix, 2025 (by equipment)",
    f"{g25.idxmax()} supplies {g25.max()/g25.sum()*100:.0f}% of the {g25.sum():,.0f} GWh reported; wind + hydro + solar = {g25[[k for k in ['Wind','Hydro','Solar'] if k in g25]].sum()/g25.sum()*100:.1f}%.",
    dict(label="Equipment", unit="category", values=g25.index.tolist()), [dict(name="Generation 2025", unit=GWH, values=g25.values.tolist())], SRC,
    ["Equipment categories as grouped by the reports; the total is the sum of the listed categories."], year=2025))
ren = (gen[["Hydro", "Wind", "Solar"]].sum(axis=1, min_count=2) / gen.sum(axis=1, min_count=4) * 100).dropna()
add(R.make_spec("renewable_share_generation", "bar", "Supply", "Renewables' share of generation (hydro + wind + solar)",
    f"The renewable share reached {ren.iloc[-1]:.1f}% in {ren.index[-1]} (it was {ren.iloc[0]:.1f}% in {ren.index[0]}).",
    dict(YEAR, values=ren.index.tolist()), [dict(name="Renewable share", unit="% of generation", values=ren.round(2).tolist())], SRC,
    [CAVEAT_GAPS, "Share of the equipment categories listed in the reports, not of national consumption."]))

# 11 sales growth variation (growth chart)
yo = {}
for k, s in {"BT": bt, "MT": mt, "HT": ht}.items():       # only true consecutive years
    s = s.sort_index(); yo[k] = pd.Series({y: (s[y] / s[y - 1] - 1) * 100 for y in s.index if (y - 1) in s.index})
gy_ = sorted(set.intersection(*[set(x.index) for x in yo.values()]))
add(R.make_spec("sales_growth_heatmap", "heatmap", "Sales", "Year-over-year growth of sales by voltage level",
    "Low-voltage and medium-voltage sales fell in 2020; high-voltage sales are the most volatile (colour scale centred on 0%).",
    dict(YEAR, values=gy_), [dict(name="Growth", unit="% vs previous year", values=[[yo[k][y] for y in gy_] for k in ["BT", "MT", "HT"]])], SRC,
    ["Computed from consecutive years only; growth around 2011-2012 and 2016-2018 gaps is not shown.", "Colour scale diverging around 0% (blue = decline, red = growth)."],
    y=dict(label="Voltage level", values=["BT", "MT", "HT"]), scale="diverging"))

R.write_index(ENTRIES)
S.write_conflicts()
print(f"batch 1: {len(ENTRIES)} charts")
