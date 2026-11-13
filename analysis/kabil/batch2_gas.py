"""Batch 2 - gas: consumption, supply, production, customers, sales, LPG.   python -m analysis.kabil.batch2_gas"""
from __future__ import annotations
import numpy as np, pandas as pd
from . import series as S
from .batchlib import Batch, YEAR, SRC, GAPS, frame, fold, cagr, yrs

B = Batch("2-gas")
KTEP = "ktep"
TOTAL_DEF = ("'TOTAL' gas consumption changes meaning: up to 2015 it is all gas burned (power plants + industry + others); from 2019 the reports only give "
             "customer consumption by pressure level (power plants excluded). The two periods are therefore charted separately.")


def pw(name, pat, **kw): return S.pull(name, "gas_consumption", "^Gas consumption — " + pat, KTEP, **kw)


@B.guard
def gas_use_by_user():
    d = frame(**{"STEG power plants": pw("a", r"STEG$"), "IPP Radès (power plant)": pw("b", r"IPP Rad(è|)s$"), "Other users (industry, households...)": pw("c", r"Hors STEG( et IPP)?$")})
    y = yrs(d)
    t = d.loc[y].sum(axis=1)
    B.add(__import__("analysis.kabil.render", fromlist=["x"]).make_spec(
        "gas_use_by_user", "stacked_bar", "Gas", "Natural gas use by type of user, 2001-2015",
        f"Gas use rose from {t.iloc[0]:,.0f} ktep ({y[0]}) to {t.iloc[-1]:,.0f} ktep ({y[-1]}); STEG power plants take {d.loc[y[-1], 'STEG power plants']/t.iloc[-1]*100:.0f}% in {y[-1]}.",
        dict(YEAR, values=y), [dict(name=c, unit=KTEP, values=d.loc[y, c].tolist()) for c in d.columns], SRC,
        [GAPS, "Includes gas burned for electricity generation (STEG and the independent producer at Radès); " + TOTAL_DEF]))


@B.guard
def gas_use_total_trend():
    from .render import make_spec
    t = S.pull("t", "gas_consumption", r"^Gas consumption — TOTAL$", KTEP, table="Utilisations du gaz par secteur")
    p = frame(a=pw("a", r"STEG$"), b=pw("b", r"IPP Rad(è|)s$"), c=pw("c", r"Hors STEG( et IPP)?$"))
    t15 = p.loc[[2015]].sum(axis=1)
    t = pd.concat([t, t15]).sort_index()
    B.add(make_spec("gas_use_total_trend", "line", "Gas", "Total natural gas use, 2001-2015",
        f"Total gas use grew {cagr(t)*100:.1f}% a year, from {t.iloc[0]:,.0f} ktep ({t.index[0]}) to {t.iloc[-1]:,.0f} ktep ({t.index[-1]}).",
        dict(YEAR, values=t.index.tolist()), [dict(name="Total gas use", unit=KTEP, values=t.tolist())], SRC,
        [GAPS, "2015 is the sum of STEG + IPP + other users (no TOTAL line in that table). " + TOTAL_DEF]))


@B.guard
def gas_customers_pressure():
    from .render import make_spec
    d = frame(**{k: S.pull(k, "gas_consumption", r"^Gas consumption — (NIVEAU DE PRESSION — )?" + p, KTEP, table="pression") for k, p in
                 {"High pressure (industry)": "Haute [Pp]ression$", "Medium pressure": "Moyenne [Pp]ression$", "Low pressure (households)": "Basse [Pp]ression$"}.items()})
    y = yrs(d)
    t = d.loc[y].sum(axis=1)
    B.add(make_spec("gas_by_pressure_stacked", "stacked_bar", "Gas", "Customer gas consumption by pressure level",
        f"Customer consumption was {t.iloc[0]:,.0f} ktep in {y[0]} and {t.iloc[-1]:,.0f} ktep in {y[-1]}; low pressure (households) is {d.loc[y[-1]].iloc[2]/t.iloc[-1]*100:.0f}% in {y[-1]}.",
        dict(YEAR, values=y), [dict(name=c, unit=KTEP, values=d.loc[y, c].tolist()) for c in d.columns], SRC,
        [GAPS, "Customers only: gas burned by STEG power plants is not part of this table (see the 2001-2015 gas-use chart)."]))
    last = int(y[-1]); v = d.loc[last]
    B.add(make_spec("gas_pressure_donut", "donut", "Gas", f"Customer gas consumption by pressure level, {last}",
        f"High pressure takes {v.iloc[0]/v.sum()*100:.0f}% of the {v.sum():,.0f} ktep, medium {v.iloc[1]/v.sum()*100:.0f}%, low {v.iloc[2]/v.sum()*100:.0f}%.",
        dict(label="Pressure level", unit="category", values=d.columns.tolist()), [dict(name=f"Consumption {last}", unit=KTEP, values=v.tolist())], SRC,
        ["Customers only; power plants excluded."], year=last))


@B.guard
def gas_sector_2020():
    from .render import make_spec
    secs = {"Food & tobacco": "Industries alimentaires.*", "Chemicals": "Industries chimiques", "Building materials": "Industries des matériaux.*", "Misc. industry": "Industries diverses",
            "Paper & publishing": "Industries du papier.*", "Textile": "Industries du textile", "Extractive": "Industries extractives", "Basic metals": "Industries métallurgiques.*",
            "Agriculture & pumping": "Agriculture et pompage", "Services": "Services", "Tourism": "Tourisme", "Transport": "Transport"}
    v = {k: S.pull(k, "gas_consumption", "^Gas consumption — (INDUSTRIES|AUTRES)", KTEP, leaf=p, exclude="SOUS").get(2020) for k, p in secs.items()}
    v = pd.Series(v).dropna()
    L, V = fold(v.index.tolist(), v.values.tolist(), keep=5)
    B.add(make_spec("gas_sector_donut_2020", "donut", "Gas", "Gas consumption by economic sector, 2020",
        f"{L[0]} is the largest gas-consuming sector ({V[0]/sum(V)*100:.0f}% of {sum(V):,.0f} ktep).",
        dict(label="Sector", unit="category", values=L), [dict(name="Gas 2020", unit=KTEP, values=V)], SRC,
        ["Customers by economic sector (industry, services, tourism, transport, agriculture); the 2020 table. Power plants excluded."], year=2020))
    s = v.sort_values()
    B.add(make_spec("gas_sector_ranked_2020", "hbar", "Gas", "Gas consumption by sector, ranked (2020)",
        f"{s.index[-1]} ({s.iloc[-1]:,.0f} ktep) and {s.index[-2]} ({s.iloc[-2]:,.0f} ktep) lead; {s.index[0]} is the smallest ({s.iloc[0]:,.1f} ktep).",
        dict(label="Sector", unit="category", values=s.index.tolist()), [dict(name="Gas 2020", unit=KTEP, values=s.values.tolist())], SRC, ["Power plants excluded."]))


@B.guard
def gas_supply():
    from .render import make_spec
    TBL = "prelevements|quantites totales|disponibilites totales"   # the 'total gas available / withdrawn' table of each report
    alg = S.pull("alg", "gas_supply", r"^Gas supply — (GAZ ALGERIEN — TOTAL GAZ ALGERIEN.*|GAZ ALGERIEN)$", KTEP, table=TBL)
    tot = S.pull("tot", "gas_supply", r"^Gas supply — (TOTAL GENERAL|TOTAL\*\*|TOTAL)$", KTEP, table=TBL)
    d = frame(**{"Algerian gas (royalty + purchases)": alg, "National fields (incl. commercial gas)": (tot - alg)})
    d = d.dropna()
    y = [int(i) for i in d.index]
    last = max(y); v = d.loc[last]
    B.add(make_spec("gas_supply_stacked", "stacked_bar", "Gas", "Gas available to STEG by origin",
        f"Algerian gas covers {v.iloc[0]/v.sum()*100:.0f}% of the {v.sum():,.0f} ktep available in {last} (it was {d.iloc[0,0]/d.iloc[0].sum()*100:.0f}% in {y[0]}).",
        dict(YEAR, values=y), [dict(name=c, unit=KTEP, values=d[c].tolist()) for c in d.columns], SRC,
        [GAPS, "National = reported total minus Algerian gas (in 2025: 5,441 - 4,182 = 1,259 ktep, equal to the sum of the national fields and commercial gas).",
         "Total gas withdrawn/available as defined in each report's supply table.", "The Algerian share jumps between 2010 (37%) and 2019 (69%); part of this may come from a different definition of Algerian gas in the older reports (not verified)."]))
    B.add(make_spec("gas_supply_donut", "donut", "Gas", f"Gas available to STEG by origin, {last}",
        f"Algerian gas supplies {v.iloc[0]/v.sum()*100:.0f}% of the gas available, national fields {v.iloc[1]/v.sum()*100:.0f}%.",
        dict(label="Origin", unit="category", values=d.columns.tolist()), [dict(name=f"Gas {last}", unit=KTEP, values=v.tolist())], SRC,
        ["National = total minus Algerian gas."], year=last))
    # national fields 2025 (largest fields)
    f = S.rows("gas_supply", r"^Gas supply — GAZ [A-Z]", unit=KTEP, table="prelevements")
    f = f[(f.year == 2025) & ~f.criteria.str.contains("ALGERIEN|COMMERCIAL")]
    s = f.set_index("criteria").value
    s.index = [i.replace("Gas supply — GAZ ", "").title() for i in s.index]
    s = s[s > 0].sort_values()
    if len(s):
        B.add(make_spec("gas_national_fields_2025", "hbar", "Gas", "National gas fields, 2025 (ktep)",
            f"{s.index[-1]} is the largest national field ({s.iloc[-1]:,.0f} ktep, {s.iloc[-1]/s.sum()*100:.0f}% of national field gas).",
            dict(label="Field", unit="category", values=s.index.tolist()), [dict(name="Gas 2025", unit=KTEP, values=s.values.tolist())], SRC,
            ["Fields as grouped in the 2025 report; commercial gas (south) is shown separately in the supply table."]))


@B.guard
def gas_production():
    from .render import make_spec
    t = S.pull("t", "natural_gas_production", r"^Natural gas production — TOTAL$", KTEP)
    B.add(make_spec("gas_production_total", "bar", "Gas", "El Borma gas field output (reported total)",
        f"El Borma field output moved from {t.iloc[0]:,.0f} ktep ({t.index[0]}) to {t.iloc[-1]:,.0f} ktep ({t.index[-1]}), peaking at {t.max():,.0f} ktep ({t.idxmax()}).",
        dict(YEAR, values=t.index.tolist()), [dict(name="Production", unit=KTEP, values=t.tolist())], SRC, [GAPS, "The source table is 'Evolution de la production gaz El Borma': one field, not national production (national fields appear in the supply charts)."]))


@B.guard
def gas_customers_count():
    from .render import make_spec
    r = S.rows("gas_customers", r"^Gas customers — (Low-pressure customers|Clients gaz basse pression|Clients basse pression)$")
    def to_count(row):                       # report units are unreliable (2005 report: 120561 'thousands'): scale only genuine small values
        v, u = row.value, row.unit
        if u == "million" and v < 100: return v * 1e6
        if u == "thousands" and v < 5000: return v * 1e3
        return v
    r = r.assign(count=r.apply(to_count, axis=1)).sort_values("report").drop_duplicates("year", keep="last").set_index("year")["count"]
    r.index = r.index.astype(int)
    exact = S.pull("e1", "gas_customers", r"^Gas customers — (Basse Pression|BASSE PRESSION|BASSE PRESSION \(BP1\+BP2\)|NIVEAU DE PRESSION — BASSE PRESSION.*)$", "customers").combine_first(
        S.pull("e2", "gas_customers", r"^Gas customers — (BASSE PRESSION|BASSE PRESSION \(BP1\+BP2\)|NIVEAU DE PRESSION — BASSE PRESSION.*)$", "count"))
    bp = exact.combine_first(r).sort_index()
    B.add(make_spec("gas_customers_low_pressure", "line", "Gas", "Low-pressure gas customers (households), 2000-2025",
        f"Low-pressure gas customers grew from {bp.iloc[0]/1e3:,.0f} thousand ({bp.index[0]}) to {bp.iloc[-1]/1e6:.2f} million ({bp.index[-1]}).",
        dict(YEAR, values=bp.index.tolist()), [dict(name="Low-pressure customers", unit="customers", values=bp.tolist())], SRC,
        ["Exact customer counts are used where reports give them; otherwise values rounded to thousands/millions. The 2005 report mislabels counts as 'thousands' (corrected by magnitude).", GAPS]))
    mp = frame(hp=S.pull("hp", "gas_customers", r"^Gas customers — (Haute Pression|HAUTE PRESSION.*)$", "customers").combine_first(S.pull("hp2", "gas_customers", r"HAUTE PRESSION", "count")),
               mp=S.pull("mp", "gas_customers", r"^Gas customers — (Moyenne Pression|MOYENNE PRESSION.*)$", "customers").combine_first(S.pull("mp2", "gas_customers", r"MOYENNE PRESSION", "count")))
    mp = mp.dropna(thresh=2)
    B.add(make_spec("gas_customers_hp_mp", "bar", "Gas", "High- and medium-pressure gas customers",
        f"Medium-pressure customers went from {mp.mp.iloc[0]:,.0f} ({mp.index[0]}) to {mp.mp.iloc[-1]:,.0f} ({mp.index[-1]}); high pressure from {mp.hp.iloc[0]:,.0f} to {mp.hp.iloc[-1]:,.0f}.",
        dict(YEAR, values=[int(i) for i in mp.index]), [dict(name="High pressure", unit="customers", values=mp.hp.tolist()), dict(name="Medium pressure", unit="customers", values=mp.mp.tolist())], SRC, [GAPS, "Medium-pressure customers drop from 893 (2005) to 160 (2008) between two reports: the older report most likely counts differently (not verified)."]))


@B.guard
def gas_sales():
    from .render import make_spec
    t = S.pull("t", "gas_sales_or_use", r"^Gas sales or use — Ventes gaz$", KTEP)
    hp = S.pull("hp", "gas_sales_or_use", r"^Gas sales or use — Ventes gaz haute pression$", KTEP)
    bp = S.pull("bp", "gas_sales_or_use", r"^Gas sales or use — Ventes gaz basse pression$", KTEP)
    B.add(make_spec("gas_sales_trend", "line", "Gas", "Gas sales by STEG, 2016-2025",
        f"Gas sales moved from {t.iloc[0]:,.0f} ktep ({t.index[0]}) to {t.iloc[-1]:,.0f} ktep ({t.index[-1]}).",
        dict(YEAR, values=t.index.tolist()),
        [dict(name="Total gas sales", unit=KTEP, values=t.tolist())] + ([dict(name="High pressure", unit=KTEP, values=[hp.get(i) for i in t.index])] if len(hp) else []) + ([dict(name="Low pressure", unit=KTEP, values=[bp.get(i) for i in t.index])] if len(bp) else []),
        SRC, ["Sales to customers (power plants excluded)."]))


@B.guard
def gpl_production():
    from .render import make_spec
    d = frame(**{k: S.pull(k, "gpl_production", "^LPG production — " + p + "$", "kTM") for k, p in {"Butane": "BUTANE", "Propane": "PROPANE", "Gazoline": "GAZOLINE"}.items()})
    d.index = d.index.astype(int); y = yrs(d)
    t = d.loc[y].sum(axis=1)
    B.add(make_spec("lpg_production_stacked", "stacked_bar", "Gas", "LPG and gasoline production (butane / propane / gazoline)",
        f"Output moved from {t.iloc[0]:,.0f} kt ({y[0]}) to {t.iloc[-1]:,.0f} kt ({y[-1]}); propane is {d.loc[y[-1],'Propane']/t.iloc[-1]*100:.0f}% in {y[-1]}.",
        dict(YEAR, values=y), [dict(name=c, unit="kt", values=d.loc[y, c].tolist()) for c in d.columns], SRC, [GAPS, "kTM = thousand tonnes."]))
    last = y[-1]; v = d.loc[last]
    B.add(make_spec("lpg_donut", "donut", "Gas", f"LPG production mix, {last}",
        f"{v.idxmax()} is {v.max()/v.sum()*100:.0f}% of the {v.sum():,.0f} kt produced.",
        dict(label="Product", unit="category", values=d.columns.tolist()), [dict(name=f"Production {last}", unit="kt", values=v.tolist())], SRC, ["kTM = thousand tonnes."], year=last))


B.finish()
