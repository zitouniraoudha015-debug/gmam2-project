"""Batch 3 - energy (power-plant fuels, primary energy balance) and electricity prices.   python -m analysis.kabil.batch3_energy_prices

Price indices are re-based to 100 in the first year of each report, so every price chart uses ONE report only.
"""
from __future__ import annotations
import numpy as np, pandas as pd
from . import series as S
from .render import make_spec
from .batchlib import Batch, YEAR, SRC, GAPS, frame, fold, cagr, yrs

B = Batch("3-energy-prices")
KTEP = "ktep"


# ------------------------------------------------------------------ energy
@B.guard
def power_plant_fuels():
    pp = lambda n, leaf: S.pull(n, "power_plant_fuel_consumption", "^Power plant fuel consumption", KTEP, leaf=leaf)
    d = frame(**{"Natural gas (STEG)": pp("a", r"Gaz [Nn]aturel"), "Natural gas (IPP Radès)": pp("b", r"Gaz naturel IPP Radès"),
                 "Heavy fuel oil": pp("c", r"Fuel-Lourd"), "Gas oil": pp("d", r"Gas-Oil")})
    y = yrs(d); tot = d.loc[y].sum(axis=1)
    gas = (d.loc[y, "Natural gas (STEG)"] + d.loc[y, "Natural gas (IPP Radès)"]) / tot * 100
    B.add(make_spec("powerplant_fuels_stacked", "stacked_bar", "Energy", "Fuel burned in power plants (STEG + IPP)",
        f"Fuel use for electricity went from {tot.iloc[0]:,.0f} ktep ({y[0]}) to {tot.iloc[-1]:,.0f} ktep ({y[-1]}); natural gas is {gas.iloc[-1]:.0f}% in {y[-1]}.",
        dict(YEAR, values=y), [dict(name=c, unit=KTEP, values=d.loc[y, c].fillna(0).tolist()) for c in d.columns], SRC,
        [GAPS, "Only reports up to 2010 carry this table; later years appear in the generation charts."]))
    B.add(make_spec("powerplant_gas_share", "line", "Energy", "Natural gas share of power-plant fuel",
        f"Gas covers {gas.iloc[0]:.0f}% of power-plant fuel in {y[0]} and {gas.iloc[-1]:.0f}% in {y[-1]}.",
        dict(YEAR, values=y), [dict(name="Gas share of fuel (ktep)", unit="%", values=gas.round(1).tolist())], SRC, [GAPS, "Share of the four fuels listed (energy content, ktep)."], zero=False))
    last = y[-1]; v = d.loc[last].fillna(0)
    B.add(make_spec("powerplant_fuel_donut", "donut", "Energy", f"Power-plant fuel mix, {last}",
        f"{v.idxmax()} is {v.max()/v.sum()*100:.0f}% of the {v.sum():,.0f} ktep burned.",
        dict(label="Fuel", unit="category", values=d.columns.tolist()), [dict(name=f"Fuel {last}", unit=KTEP, values=v.tolist())], SRC, ["Energy content in ktep."], year=last))


@B.guard
def primary_energy():
    pe = lambda n, pat: S.pull(n, "primary_energy_balance", "^Primary energy balance — " + pat, KTEP, leaf=None)
    res = frame(**{"Natural gas": pe("a", r"RESSOURCES — Gaz Naturel.*"), "Crude oil": pe("b", r"RESSOURCES — Pétrole Brut.*"), "Hydro": pe("c", r"RESSOURCES — Hydraulique.*"), "Wind": pe("d", r"RESSOURCES — Eolienne.*")})
    con = frame(**{"Natural gas": pe("a", r"CONSOMMATION — Gaz Naturel.*"), "Petroleum": pe("b", r"CONSOMMATION — Pétrole.*"), "Coke": pe("c", r"CONSOMMATION — Coke.*"), "Hydro": pe("d", r"CONSOMMATION — Hydraulique.*"), "Wind": pe("e", r"CONSOMMATION — Eolienne.*")})
    tr, tc = pe("t", r"RESSOURCES — TOTAL.*"), pe("t2", r"CONSOMMATION — TOTAL.*")
    y = max(res.index)
    v = res.loc[y].fillna(0); v = v[v > 0]
    B.add(make_spec("energy_resources_donut", "donut", "Energy", f"Primary energy resources, {y}",
        f"{v.idxmax()} makes up {v.max()/v.sum()*100:.0f}% of the {v.sum():,.0f} ktep of primary resources.",
        dict(label="Source", unit="category", values=v.index.tolist()), [dict(name=f"Resources {y}", unit=KTEP, values=v.tolist())], SRC,
        ["National primary energy balance ('Bilan national de l'energie primaire 2004-2005'), only present in the 2005 report; wind and hydro are small."], year=int(y)))
    c = con.loc[y].fillna(0); c = c[c > 0]
    B.add(make_spec("energy_consumption_donut", "donut", "Energy", f"Primary energy consumption, {y}",
        f"{c.idxmax()} accounts for {c.max()/c.sum()*100:.0f}% of the {c.sum():,.0f} ktep consumed.",
        dict(label="Source", unit="category", values=c.index.tolist()), [dict(name=f"Consumption {y}", unit=KTEP, values=c.tolist())], SRC,
        ["Same table as the resources chart (national primary energy balance, 2005 report)."], year=int(y)))
    yy = sorted(set(tr.index) & set(tc.index))
    B.add(make_spec("energy_resources_vs_consumption", "bar", "Energy", "Primary energy: resources vs consumption",
        f"Resources were {tr.loc[yy[-1]]:,.0f} ktep and consumption {tc.loc[yy[-1]]:,.0f} ktep in {yy[-1]}: national consumption exceeds national resources by {tc.loc[yy[-1]]-tr.loc[yy[-1]]:,.0f} ktep (the report's own energy balance line, -543 ktep in 2005).",
        dict(YEAR, values=yy), [dict(name="Resources", unit=KTEP, values=tr.loc[yy].tolist()), dict(name="Consumption", unit=KTEP, values=tc.loc[yy].tolist())], SRC, [GAPS]))


# ------------------------------------------------------------------ prices
def P(name, pat, report, **kw):
    return S.pull(name, "price_indices", r"^Price indices — " + pat + "$", "index", kind="index", report=report, **kw)


def idx_note(rep, base): return [f"Index re-based to {base} = 100 in the {rep} report; each report has its own base, so only one report is used per chart.",
                                   "Price index: 100 = first year shown. Index values from different reports must not be compared."]


@B.guard
def prices_2025():
    d = frame(**{"BT price (current money)": P("a", "Indice du prix de vente moyen BT en monnaie courante", 2025),
                 "MT price (current money)": P("b", "Indice du prix de vente moyen MT en monnaie courante", 2025),
                 "Consumer prices (CPI)": P("c", "Indice général des prix à la consommation familiale", 2025),
                 "Industrial selling prices": P("d", "Indice des prix de vente des produits industriels", 2025)})
    y = [int(i) for i in d.index]
    bt, cpi = d.iloc[:, 0], d.iloc[:, 2]
    B.add(make_spec("price_index_vs_inflation_2010", "line", "Prices", "Electricity prices vs inflation, 2010-2025 (2010 = 100)",
        f"By {y[-1]}, low-voltage prices reached {bt.iloc[-1]:.0f} (below consumer prices at {cpi.iloc[-1]:.0f}) while medium-voltage prices reached {d.iloc[-1,1]:.0f} (2010 = 100).",
        dict(YEAR, values=y), [dict(name=c, unit="index (2010 = 100)", values=d[c].tolist()) for c in d.columns], SRC, idx_note(2025, 2010), zero=False))
    real = frame(**{"BT price (constant money)": P("e", "Indice du prix de vente moyen BT en monnaie constante", 2025),
                    "MT price (constant money)": P("f", "Indice du prix de vente moyen MT en monnaie constante", 2025)})
    B.add(make_spec("price_real_bt_mt_2010", "line", "Prices", "Real electricity prices (constant money), 2010 = 100",
        f"In constant money, low-voltage prices went from 100 (2010) to {real.iloc[-1,0]:.0f} ({y[-1]}) and medium-voltage to {real.iloc[-1,1]:.0f}: the real price {'fell' if real.iloc[-1,0] < 100 else 'rose'}.",
        dict(YEAR, values=[int(i) for i in real.index]), [dict(name=c, unit="index (2010 = 100)", values=real[c].tolist()) for c in real.columns], SRC, idx_note(2025, 2010), zero=False))
    g = (d[["BT price (current money)", "MT price (current money)", "Consumer prices (CPI)"]].pct_change() * 100).dropna()
    B.add(make_spec("price_yoy_growth_2010", "bar", "Prices", "Yearly price growth: electricity vs consumer prices",
        f"BT electricity prices rose {g.iloc[:,0].mean():.1f}% a year on average ({y[1]}-{y[-1]}), against {g.iloc[:,2].mean():.1f}% for consumer prices.",
        dict(YEAR, values=[int(i) for i in g.index]), [dict(name=c, unit="% vs previous year", values=g[c].round(2).tolist()) for c in ["BT price (current money)", "Consumer prices (CPI)"]], SRC, idx_note(2025, 2010)))
    hm = g.T
    B.add(make_spec("price_growth_heatmap_2010", "heatmap", "Prices", "Yearly price growth heatmap (BT, MT, consumer prices)",
        "Heatmap of yearly growth: red = prices rising faster, blue = falling (centred on 0%).",
        dict(YEAR, values=[int(i) for i in g.index]), [dict(name="Growth", unit="% vs previous year", values=hm.values.tolist())], SRC, idx_note(2025, 2010),
        y=dict(label="Index", values=hm.index.tolist()), scale="diverging"))


@B.guard
def prices_2015():
    d = frame(**{"BT price (current money)": P("a", "Indice du prix de vente moyen BT en monnaie courante", 2015), "HT-MT price (current money)": P("b", "Indice du prix de vente moyen HT & MT en monnaie courante", 2015),
                 "Consumer prices (CPI)": P("c", "Indice général des prix à la consommation familiale", 2015)}).dropna(how="all")
    y = [int(i) for i in d.index]
    B.add(make_spec("price_index_vs_inflation_2000", "line", "Prices", "Electricity prices vs inflation, 2000-2015 (2000 = 100)",
        f"By {y[-1]}, BT electricity prices were at {d.iloc[-1,0]:.0f}, HT-MT at {d.iloc[-1,1]:.0f} and consumer prices at {d.iloc[-1,2]:.0f} (2000 = 100).",
        dict(YEAR, values=y), [dict(name=c, unit="index (2000 = 100)", values=d[c].tolist()) for c in d.columns], SRC, idx_note(2015, 2000), zero=False))


@B.guard
def prices_2005():
    d = frame(**{"Average electricity price": P("a", "Indice du prix de vente moyen", 2005), "HT-MT price": P("b", "Indice du prix de vente moyen d’lectrict HT-MT en monnaie courante", 2005),
                 "Consumer prices (CPI)": P("c", "Indice général des prix consommation familiale", 2005)}).dropna(how="all")
    y = [int(i) for i in d.index]
    B.add(make_spec("price_index_vs_inflation_1990", "line", "Prices", "Electricity prices vs inflation, 1990-2005 (1990 = 100)",
        f"Over {y[0]}-{y[-1]}, the average electricity price index reached {d.iloc[-1,0]:.0f} and consumer prices {d.iloc[-1,2]:.0f}.",
        dict(YEAR, values=y), [dict(name=c, unit="index (1990 = 100)", values=d[c].tolist()) for c in d.columns], SRC, idx_note(2005, 1990), zero=False))


@B.guard
def prices_hv_2020():
    d = frame(**{"HT-MT price (current money)": P("a", "Indice du prix de vente moyen HT-MT en monnaie courante", 2020), "HT-MT price (constant money)": P("b", "Indice du prix de vente moyen HT-MT en monnaie constante", 2020)}).dropna(how="all")
    y = [int(i) for i in d.index]
    B.add(make_spec("price_ht_mt_2010_2020", "line", "Prices", "HT-MT electricity price index, 2010-2020 (current vs constant money)",
        f"The HT-MT price index went from {d.iloc[0,0]:.0f} to {d.iloc[-1,0]:.0f} in current money and {d.iloc[0,1]:.0f} to {d.iloc[-1,1]:.0f} in constant money.",
        dict(YEAR, values=y), [dict(name=c, unit="index", values=d[c].tolist()) for c in d.columns], SRC, idx_note(2020, "the first year shown"), zero=False))


@B.guard
def prices_hydrocarbons():
    h = P("a", "Indice des prix des Hydrocarbures", 2010)
    B.add(make_spec("price_hydrocarbons_2010", "bar", "Prices", "Hydrocarbon price index (2010 report)",
        f"The hydrocarbon price index moved from {h.iloc[0]:.0f} ({h.index[0]}) to {h.iloc[-1]:.0f} ({h.index[-1]}).",
        dict(YEAR, values=[int(i) for i in h.index]), [dict(name="Hydrocarbon price index", unit="index", values=h.tolist())], SRC, idx_note(2010, "the base year of that report") + [GAPS]))


B.finish()
