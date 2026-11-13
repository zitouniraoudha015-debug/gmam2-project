"""Batch 4 - infrastructure: electricity network, gas network, new connections, reliability.   python -m analysis.kabil.batch4_infrastructure"""
from __future__ import annotations
import numpy as np, pandas as pd
from . import series as S
from .render import make_spec
from .batchlib import Batch, YEAR, SRC, GAPS, frame, fold, cagr, yrs

B = Batch("4-infrastructure")


# ------------------------------------------------------------------ electricity network
@B.guard
def hv_lines():
    en = lambda n, p: S.pull(n, "electricity_network", "^Electricity network", "km", leaf=p)
    d = frame(**{"90 kV": en("a", r"90 kv"), "150 kV": en("b", r"150 kv"), "225 kV": en("c", r"225 kv"), "400 kV": en("d", r"400 kv")})
    y = [int(i) for i in d.index if d.loc[i, ["90 kV", "150 kV", "225 kV"]].notna().all()]
    tot = d.loc[y].sum(axis=1)
    B.add(make_spec("hv_lines_by_voltage", "stacked_bar", "Infrastructure", "High-voltage transmission lines by voltage level",
        f"Transmission lines grew from {tot.iloc[0]:,.0f} km ({y[0]}) to {tot.iloc[-1]:,.0f} km ({y[-1]}); 400 kV lines appear in the data from {int(d['400 kV'].dropna().index.min())}.",
        dict(YEAR, values=y), [dict(name=c, unit="km", values=d.loc[y, c].fillna(0).tolist()) for c in d.columns], SRC,
        [GAPS, "400 kV is reported only for 2019, 2020 and 2024: blanks (before 2019 and in 2025) mean 'not reported', not zero, so the 2025 total may be understated."]))
    full = [i for i in y if d.loc[i].notna().all()]
    last = full[-1]; v = d.loc[last]
    B.add(make_spec("hv_lines_donut", "donut", "Infrastructure", f"Transmission line length by voltage, {last}",
        f"{v.idxmax()} lines are {v.max()/v.sum()*100:.0f}% of the {v.sum():,.0f} km of high-voltage lines.",
        dict(label="Voltage", unit="category", values=d.columns.tolist()), [dict(name=f"Length {last}", unit="km", values=v.tolist())], SRC, [f"{last} is the latest year in which all four voltage classes (incl. 400 kV) are reported."], year=last))


@B.guard
def distribution_lines():
    en = lambda n, p: S.pull(n, "electricity_network", "^Electricity network", "km", leaf=p)
    d = frame(**{"Medium-voltage lines": en("a", r"Lignes Moyenne Tension.*"), "Low-voltage lines": en("b", r"Lignes Basse Tension.*")})
    y = yrs(d); tot = d.loc[y].sum(axis=1)
    B.add(make_spec("distribution_lines_stacked", "stacked_bar", "Infrastructure", "Distribution network length (MT + BT)",
        f"MT+BT lines grew from {tot.iloc[0]:,.0f} km ({y[0]}) to {tot.iloc[-1]:,.0f} km ({y[-1]}), +{cagr(tot)*100:.1f}% a year.",
        dict(YEAR, values=y), [dict(name=c, unit="km", values=d.loc[y, c].tolist()) for c in d.columns], SRC, [GAPS]))
    ps = S.pull("p", "electricity_network", "^Electricity network — Nombre de postes", "count", table="Evolution du reseau de distribution")
    if len(ps):
        B.add(make_spec("mt_bt_substations", "bar", "Infrastructure", "MT/BT transformer substations",
            f"The number of MT/BT substations rose from {ps.iloc[0]:,.0f} ({ps.index[0]}) to {ps.iloc[-1]:,.0f} ({ps.index[-1]}).",
            dict(YEAR, values=[int(i) for i in ps.index]), [dict(name="MT/BT substations", unit="substations", values=ps.tolist())], SRC, [GAPS, "Stock of MT/BT transformer substations from the distribution-network tables (renewal-programme tables are not used)."]))
    if len(y):
        ratio = (d.loc[y, "Low-voltage lines"] / d.loc[y, "Medium-voltage lines"])
        B.add(make_spec("bt_to_mt_ratio", "line", "Infrastructure", "Low-voltage vs medium-voltage line length (ratio)",
            f"There are {ratio.iloc[-1]:.1f} km of low-voltage line per km of medium-voltage line in {y[-1]} (was {ratio.iloc[0]:.1f} in {y[0]}).",
            dict(YEAR, values=y), [dict(name="BT km per MT km", unit="ratio", values=ratio.round(2).tolist())], SRC, [GAPS]))


# ------------------------------------------------------------------ gas network
@B.guard
def gas_network():
    g = lambda n, p: S.pull(n, "gas_network_length", "^Gas network length", "km", leaf=p)
    d = frame(**{"Transmission & sub-transmission": g("a", r"[Tt]ransport et [Rr]épartition"), "Distribution": g("b", r"Distribution")})
    y = yrs(d); tot = d.loc[y].sum(axis=1)
    B.add(make_spec("gas_network_stacked", "stacked_area", "Infrastructure", "Gas network length, 2000-2025",
        f"The gas network grew from {tot.iloc[0]:,.0f} km ({y[0]}) to {tot.iloc[-1]:,.0f} km ({y[-1]}); distribution mains are {d.loc[y[-1], 'Distribution']/tot.iloc[-1]*100:.0f}% of it.",
        dict(YEAR, values=y), [dict(name=c, unit="km", values=d.loc[y, c].tolist()) for c in d.columns], SRC, [GAPS, "Area drawn straight between available years."]))
    B.add(make_spec("gas_network_growth", "bar", "Infrastructure", "Gas distribution mains added per year (km)",
        f"Distribution mains grew {cagr(d['Distribution'].dropna())*100:.1f}% a year over {y[0]}-{y[-1]}.",
        dict(YEAR, values=[int(i) for i in d["Distribution"].diff().dropna().index if (i - 1) in d.index]),
        [dict(name="Added km (vs previous year)", unit="km", values=[float(d["Distribution"][i] - d["Distribution"][i - 1]) for i in d["Distribution"].diff().dropna().index if (i - 1) in d.index])], SRC,
        ["Only consecutive years with a value are shown."]))


# ------------------------------------------------------------------ connections
@B.guard
def connections():
    c = S.pull_all = None
    rows = S.rows("network_connections", "^Network connections", kind="absolute", unit="connections")
    rows = rows.drop_duplicates(["criteria", "year"])
    p = rows.pivot_table(index="criteria", columns="year", values="value", aggfunc="first")
    p.index = [i.replace("Network connections — ", "") for i in p.index]
    tot = p.loc["Total"]; p = p.drop("Total")
    y = [int(c_) for c_ in p.columns]
    en = {"Milieux urbains": "Urban areas", "Milieux ruraux": "Rural areas", "Milieux agricoles": "Agricultural (pumping)", "Milieux tertiaires et industriels": "Tertiary & industrial"}
    names = [en.get(i, i) for i in p.index]
    B.add(make_spec("connections_by_area_bar", "bar", "Infrastructure", "New network connections by area type",
        f"{int(tot[y[-1]]):,.0f} connections were made in {y[-1]} ({(tot[y[-1]]/tot[y[0]]-1)*100:+.1f}% vs {y[0]}); urban areas take {p.loc['Milieux urbains', y[-1]]/tot[y[-1]]*100:.0f}%.",
        dict(label="Area type", unit="category", values=names), [dict(name=str(int(c_)), unit="connections", values=p[c_].tolist()) for c_ in p.columns], SRC,
        ["Table 'Nombre de branchements' (number of connections); the four area types add up to the reported total."]))
    last = y[-1]
    B.add(make_spec("connections_donut", "donut", "Infrastructure", f"New network connections by area type, {last}",
        f"Urban areas account for {p.loc['Milieux urbains', last]/tot[last]*100:.0f}% of the {int(tot[last]):,} new connections; rural areas {p.loc['Milieux ruraux', last]/tot[last]*100:.0f}%.",
        dict(label="Area type", unit="category", values=names), [dict(name=f"Connections {last}", unit="connections", values=p[last].tolist())], SRC, ["Number of connections made in the year."], year=int(last)))


# ------------------------------------------------------------------ reliability
def rel(name, crit, table=None, kind="unknown_unit", unit=None):
    return S.pull(name, "network_reliability", "^Network reliability — " + crit + "$", unit, kind=kind, table=table)


@B.guard
def reliability_rates():
    fr = rel("f", r"Taux( de fr(é|e)quence)?", table="frequence"); gr = rel("g", r"Taux( de gravit(é|e))?", table="gravite")
    d = frame(**{"Frequency rate": fr, "Severity rate": gr}).dropna(how="all")
    y = [int(i) for i in d.index]
    B.add(make_spec("reliability_frequency", "line", "Infrastructure", "Network reliability: frequency rate of incidents",
        f"The frequency rate went from {fr.iloc[0]:.2f} ({fr.index[0]}) to {fr.iloc[-1]:.2f} ({fr.index[-1]}).",
        dict(YEAR, values=[int(i) for i in fr.index]), [dict(name="Frequency rate", unit="as reported (no unit given)", values=fr.round(3).tolist())], SRC,
        [GAPS, "'Taux de fréquence' as printed in the reports; the unit is not stated in the data."], zero=False))
    B.add(make_spec("reliability_severity", "line", "Infrastructure", "Network reliability: severity rate of incidents",
        f"The severity rate went from {gr.iloc[0]:.2f} ({gr.index[0]}) to {gr.iloc[-1]:.2f} ({gr.index[-1]}).",
        dict(YEAR, values=[int(i) for i in gr.index]), [dict(name="Severity rate", unit="as reported (no unit given)", values=gr.round(3).tolist())], SRC,
        [GAPS, "'Taux de gravité' as printed in the reports; the unit is not stated in the data."], zero=False))


@B.guard
def reliability_per_100km():
    dd = S.pull("dd", "network_reliability", r"^Network reliability — (Dd|DD\*\*|DD/100 km|DD aux 100 km)$", None, kind="unknown_unit")
    rr = S.pull("rr", "network_reliability", r"^Network reliability — (DRR|DRR\*|DRR/100 km|DRR aux 100 km)$", None, kind="unknown_unit")
    d = frame(**{"DD per 100 km": dd, "DRR per 100 km": rr}).dropna(how="all")
    y = [int(i) for i in d.index]
    B.add(make_spec("reliability_dd_drr", "line", "Infrastructure", "Network reliability: DD and DRR per 100 km of line",
        f"DD per 100 km is {d.iloc[-1,0]:.2f} in {y[-1]} (was {d.iloc[0,0]:.2f} in {y[0]}); DRR per 100 km is {d.iloc[-1,1]:.2f} (was {d.iloc[0,1]:.2f}).",
        dict(YEAR, values=y), [dict(name=c, unit="per 100 km", values=d[c].round(3).tolist()) for c in d.columns], SRC,
        [GAPS, "Indicators named DD and DRR in the reports, expressed per 100 km of line; their definitions are not given in the data."], zero=False))


@B.guard
def energy_not_supplied():
    f = lambda n, leaf: S.pull(n, "network_reliability", "^Network reliability", "GWh", leaf=leaf)
    d = frame(**{"Incidents": f("a", r"[Ii]ncidents"), "Planned works": f("b", r"[Tt]ravaux")})
    y = yrs(d); tot = d.loc[y].sum(axis=1)
    B.add(make_spec("energy_not_supplied_stacked", "stacked_bar", "Infrastructure", "Energy not supplied: incidents vs planned works",
        f"Energy not supplied was {tot.iloc[-1]:,.1f} GWh in {y[-1]}; incidents account for {d.loc[y[-1], 'Incidents']/tot.iloc[-1]*100:.0f}% of it.",
        dict(YEAR, values=y), [dict(name=c, unit="GWh", values=d.loc[y, c].tolist()) for c in d.columns], SRC,
        [GAPS, "Labels 'incidents' and 'travaux' (works) from the reliability tables."]))
    avg = S.pull("m", "network_reliability", r"^Network reliability — .*Critère M\(1\)$", "min")
    b_ = S.pull("b", "network_reliability", r"^Network reliability — .*Critère B\(2\)$", "min")
    k = frame(**{"Criterion M(1)": avg, "Criterion B(2)": b_}).dropna(how="all")
    if len(k):
        B.add(make_spec("interruption_minutes", "bar", "Infrastructure", "Interruption time criteria M(1) and B(2) (minutes)",
            f"Criterion M(1) was {k.iloc[-1,0]:.1f} min in {k.index[-1]} (B(2): {k.iloc[-1,1]:.1f} min).",
            dict(YEAR, values=[int(i) for i in k.index]), [dict(name=c, unit="min", values=k[c].tolist()) for c in k.columns], SRC,
            [GAPS, "'Critère M(1)' and 'Critère B(2)' as printed; definitions are footnotes in the reports and are not in the data."]))


B.finish()
