"""Final selection: 8 charts telling one story about STEG electricity consumption.   python -m analysis.kabil.final_charts

Needs charts/ (run `python -m analysis.kabil.run_all` first; charts/ is git-ignored and can be deleted afterwards).
Writes analysis/outputs/kabil/final/: for each chart a PNG (modern style, final_style.py) and its JSON spec, plus index.json and
final.html (images embedded).  Two specs are built here from the data (growth by period, sector groups); the others are copied from charts/.
"""
from __future__ import annotations
import html, json, shutil, sys
import pandas as pd
from . import series as S, final_style as F
from .render import CHARTS, KABIL_OUT, ZOOM_CSS, ZOOM_JS, embed_img, make_spec

FINAL = KABIL_OUT / "final"
PNG = FINAL / "png"          # the 8 PNGs live here
JSON = FINAL / "json"        # the 8 chart JSON files live here; index.json, final.html and dashboard.html stay in final/
SRC = "STEG annual reports 2005-2025 (data/kabil)"
G = "GWh"

# (id, story step, why this chart)
STORY = [
    ("sales_total_trend", "1. How much?",
     "Opens the story: sales more than doubled, 8,160 to 17,526 GWh (+3.1%/yr). The domestic series is complete 2000-2025; the published total (incl. exports and fraud adjustments) overlays it where available."),
    ("sales_voltage_donut_2025", "2. Who consumes? (voltage)",
     "Latest-year split of the 17,526 GWh: households (low voltage) 52%, medium 41%, high 8%. One year of data, so no gaps or definition issues."),
    ("sector_group_donut_2020", "3. Who consumes? (sector groups)",
     "The structure at a glance: of the 7,537 GWh sold to medium- and high-voltage customers in 2020, industry takes 60%, water and agricultural pumping 20%, services, tourism and transport 20%. Uses the source's own industry subtotal (4,552 GWh)."),
    ("sector_ranked_bar", "4. Who consumes? (sector detail)",
     "The drill-down of the previous chart: the same 7,537 GWh across all 13 sectors, building materials first, then miscellaneous industry, services and water pumping. Shows what the groups hide."),
    ("sales_growth_by_period", "5. How fast does it grow?",
     "Average yearly growth by period and voltage level: growth slows from 4.8% to 2.6% to 1.1% a year, with high voltage flat or falling. Endpoints are years with data for all three levels, so no gaps."),
    ("peak_vs_capacity", "6. Does supply keep up?",
     "Peak demand tripled to 4,837 MW while installed capacity reached 6,155 MW. CAUTION: the capacity line changes definition (gross to net) between 2015 and 2019 (marked on the chart), so compare capacity only within each segment. The peak line is consistent."),
    ("capacity_by_type_stacked", "7. What is the capacity made of?",
     "How STEG's own fleet was built: combined cycle 364 to 2,528 MW, gas turbines the other pillar, solar PV from 2019. Adds the composition behind the capacity line, and contrasts with the generation mix next. Same gross-to-net CAUTION as the previous chart, marked on the chart; report gaps stay visible."),
    ("generation_mix_donut_2025", "8. What supplies it?",
     "Closes the story: 75% of the 19,510 GWh comes from combined-cycle plants, 21% from gas turbines, and wind + hydro + solar only 1.6%. Single-year share, no gaps."),
]

SECTOR_GROUPS = {   # the source table's own split is INDUSTRIES (subtotal 1) vs AUTRES (subtotal 2); AUTRES is divided here into pumping and services
    "Industry (8 sectors)": ["Textile & clothing", "Building materials", "Food & tobacco", "Chemicals & oil", "Basic metals", "Extractive industries",
                             "Paper & publishing", "Misc. industry"],
    "Water & agricultural pumping": ["Water pumping", "Agriculture / pumping"],
    "Services, tourism & transport": ["Services", "Tourism", "Transport & comms"],
}


# ------------------------------------------------------------------ specs built from the data
def growth_spec() -> dict:
    bt = S.pull("BT", "electricity_sales_bt", ".", G)
    mt = S.pull("MT", "electricity_sales_mt|electricity_sales$", r"Electricity sales, medium voltage — (Sales|Moyenne tension|Electricity Sales)$|Electricity sales — (Moyenne Tension|TENSION — Moyenne Tension.*|VENTES — Moyenne tension.*)$", G)
    ht = S.pull("HT", "electricity_sales_ht|electricity_sales$", r"Electricity sales, high voltage — (Sales|Ventes haute tension)$|Electricity sales — (Haute Tension|TENSION — Haute Tension.*|VENTES — Haute Tension.*)$", G)
    d = pd.concat([bt, mt, ht], axis=1, keys=["BT", "MT", "HT"]).sort_index()
    d["Total"] = d[["BT", "MT", "HT"]].sum(axis=1, min_count=3)
    periods = [(2000, 2010), (2010, 2019), (2019, 2025)]
    for a, b in periods:
        assert d.loc[[a, b]].notna().all().all(), f"missing endpoint data for {a}-{b}"
    cagr = lambda c, a, b: ((d[c][b] / d[c][a]) ** (1 / (b - a)) - 1) * 100
    names = {"BT": "Low voltage (BT)", "MT": "Medium voltage (MT)", "HT": "High voltage (HT)", "Total": "Total (BT+MT+HT)"}
    series = [dict(name=names[c], unit="% per year", values=[round(float(cagr(c, a, b)), 2) for a, b in periods]) for c in ["BT", "MT", "HT", "Total"]]
    t = series[3]["values"]
    return make_spec(
        "sales_growth_by_period", "bar", "Sales", "How fast do sales grow?",
        f"Average yearly growth of domestic sales slowed from {t[0]:.1f}% (2000–2010) to {t[1]:.1f}% (2010–2019) and {t[2]:.1f}% (2019–2025); high voltage went from +{series[2]['values'][0]:.1f}% to {series[2]['values'][1]:+.1f}%.",
        dict(label="Period", unit="period", values=[f"{a}–{b}" for a, b in periods]), series, SRC,
        ["Compound average yearly growth between the first and last year of each period (BT+MT+HT domestic sales; exports and fraud adjustments excluded).",
         "The 2019-2025 period includes the 2020 fall (BT -4.1%, MT -8.6%).",
         "Period ends (2000, 2010, 2019, 2025) are years with data for all three voltage levels; MT is missing for 2011-2012, which does not affect these endpoints."])


def sector_group_spec() -> dict:
    bar = json.loads((CHARTS / "sector_ranked_bar.json").read_text(encoding="utf-8"))
    v = dict(zip(bar["x"]["values"], bar["series"][0]["values"]))
    assert sorted(x for m in SECTOR_GROUPS.values() for x in m) == sorted(v), "sector groups must cover the 13 sectors exactly once"
    vals = [float(sum(v[x] for x in m)) for m in SECTOR_GROUPS.values()]
    tot = sum(vals)
    # check against the source table's own subtotals: INDUSTRIES (1) and AUTRES (2) in the 2020 HT-MT sector table
    ind = S.pull("ind", "electricity_sales_mt", r"INDUSTRIES — SOUS - TOTAL \(1\)", G).get(2020)
    oth = S.pull("oth", "electricity_sales_mt", r"AUTRES — SOUS - TOTAL \(2\)", G).get(2020)
    assert ind is not None and abs(vals[0] - ind) < 1 and abs(vals[1] + vals[2] - oth) < 1, f"group totals differ from source subtotals ({vals}, {ind}, {oth})"
    return make_spec(
        "sector_group_donut_2020", "donut", "Sales", "HT+MT sales by sector group, 2020",
        f"Industry takes {vals[0] / tot * 100:.0f}% of the {tot:,.0f} GWh sold to medium- and high-voltage customers; water and agricultural pumping {vals[1] / tot * 100:.0f}%, services, tourism and transport {vals[2] / tot * 100:.0f}%.",
        dict(label="Sector group", unit="category", values=list(SECTOR_GROUPS)), [dict(name="HT+MT sales 2020", unit=G, values=vals)], SRC,
        [f"Same 13 sectors and total as 'HT+MT sales by sector, ranked (2020)'; here they are grouped. Industry = the 8 industrial sectors = the source's INDUSTRIES subtotal ({ind:,.0f} GWh).",
         f"The source's 'other' subtotal ({oth:,.0f} GWh) is split here into pumping (water + agriculture) and services (services, tourism, transport).",
         "The source table covers high AND medium voltage together (2020: HT 1,178 + MT 6,359 = 7,537 GWh)."], year=2020)


BUILT = {"sales_growth_by_period": growth_spec, "sector_group_donut_2020": sector_group_spec}


# ------------------------------------------------------------------ per-chart drawing (all in final_style)
def draw(cid: str, spec: dict, out) -> None:
    if cid == "sales_total_trend":
        # spec order: [Published total, BT+MT+HT (domestic)]; domestic = main story (blue, on top), published total = orange behind it
        F.draw_line(spec, out, colors=[F.ORANGE, F.BLUE], styles=[dict(lw=2.6, ms=11, z=2), dict(lw=4.0, ms=6.8, z=4)], legend_order=[1, 0],
                    note="BT+MT+HT excludes exports and fraud / pro-rata adjustments; the published total is only available for 2000–2015, 2019–2020 and 2024–2025.")
    elif cid == "sales_voltage_donut_2025":
        F.draw_donut(spec, out, labels=["Low voltage (BT)", "Medium voltage (MT)", "High voltage (HT)"], colors=[F.VOLT_COLORS[k] for k in ("BT", "MT", "HT")],
                     note="Domestic network sales only (BT + MT + HT); exports and fraud adjustments are not included.")
    elif cid == "sector_group_donut_2020":
        F.draw_donut(spec, out, colors=[F.BLUE, F.CYAN, F.MAGENTA],
                     note="Industry = the 8 industrial sectors (source subtotal 4,552 GWh); the source's other subtotal (2,985 GWh) is split here into pumping and services. Same total as the next chart.")
    elif cid == "sector_ranked_bar":
        F.draw_hbar(spec, out, note="Source table 'HT-MT sales by sector' covers high and medium voltage together (2020: HT 1,178 + MT 6,359 = 7,537 GWh, the sum of these 13 sectors).")
    elif cid == "sales_growth_by_period":
        F.draw_grouped_bars(spec, out, colors=[F.VOLT_COLORS["BT"], F.VOLT_COLORS["MT"], F.VOLT_COLORS["HT"], F.INK2], nd=1,
                            note="Compound average yearly growth between the first and last year of each period. The 2019–2025 period includes the 2020 fall (BT −4.1%, MT −8.6%).")
    elif cid == "peak_vs_capacity":
        F.draw_line(spec, out, colors=[F.BLUE, F.ORANGE], styles=[dict(lw=4.0, ms=6.8, z=4), dict(lw=3.4, ms=9, z=3)], vline=(2017, "Capacity definition changes\n(gross → net)"),
                    note="Installed capacity is 'gross' in the 2002–2015 tables and 'net' from 2019, so compare it only within each segment (e.g. STEG steam plants 1,040 → 660 MW). The peak series is consistent.")
    elif cid == "capacity_by_type_stacked":
        names = ["Combined cycle", "Steam plants", "Gas turbines", "Hydro", "Wind", "Solar"]
        assert [s["name"] for s in spec["series"]] == ["Combined cycle", "Steam", "Gas turbines", "Hydro", "Wind", "Solar PV"]
        F.draw_stacked_bars(spec, out, colors=[F.GEN_COLORS[n] for n in names], labels=names[:5] + ["Solar PV"], vline=(2017, "Capacity definition changes\n(gross → net)"),
                            note="STEG-owned plants only (independent producers and private renewables excluded), so totals are below the national capacity of the previous chart. Gross in 2002–2015, net from 2019: compare within each segment. Solar PV is 10–20 MW (too small to see).")
    elif cid == "generation_mix_donut_2025":
        names = ["Combined cycle", "Steam plants", "Gas turbines", "Hydro", "Wind", "Solar"]
        F.draw_donut(spec, out, labels=names, colors=[F.GEN_COLORS[n] for n in names],
                     note="Equipment categories as grouped in the STEG reports; wind + hydro + solar = 1.6% of the total.")
    else:
        raise KeyError(cid)


def validate(spec: dict, png) -> None:
    n = len(spec["x"]["values"])
    for s in spec["series"]:
        assert len(s["values"]) == n, f"{spec['id']}: series '{s['name']}' length {len(s['values'])} != {n}"
        assert s.get("unit"), f"{spec['id']}: series '{s['name']}' has no unit"
    for k in ("id", "type", "section", "title", "takeaway", "x", "series", "source", "caveats"):
        assert k in spec, f"{spec['id']}: missing {k}"
    from PIL import Image
    w, h = Image.open(png).size
    assert w >= 2000 and h >= 1200, f"{png}: only {w}x{h}"


def build() -> list[dict]:
    if not (CHARTS / "index.json").exists():
        sys.exit("charts/ is missing: run `python -m analysis.kabil.run_all` first (charts/ is git-ignored and rebuilt on demand).")
    FINAL.mkdir(parents=True, exist_ok=True)
    PNG.mkdir(parents=True, exist_ok=True); JSON.mkdir(parents=True, exist_ok=True)
    for old in list(FINAL.glob("*")) + list(PNG.glob("*")) + list(JSON.glob("*")):
        if old.is_file(): old.unlink()
    out = []
    for n, (cid, step, why) in enumerate(STORY, 1):
        if cid in BUILT:
            spec = BUILT[cid]()
            (JSON / f"{cid}.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False, allow_nan=False), encoding="utf-8")
        else:
            shutil.copy2(CHARTS / f"{cid}.json", JSON / f"{cid}.json")           # spec identical to the one in the 63-chart set
            spec = json.loads((JSON / f"{cid}.json").read_text(encoding="utf-8"))
        draw(cid, spec, PNG / f"{cid}.png")
        validate(spec, PNG / f"{cid}.png")
        out.append(dict(order=n, id=cid, file=f"json/{cid}.json", png=f"png/{cid}.png", title=spec["title"], type=spec["type"], section=spec["section"],
                        story_step=step, takeaway=spec["takeaway"], reason=why, caveats=spec["caveats"]))
    (FINAL / "index.json").write_text(json.dumps(dict(note=f"Final selection: {len(out)} charts in story order (how much, who, growth, supply vs demand, capacity, supply mix).", charts=out),
                                                  indent=1, ensure_ascii=False), encoding="utf-8")
    write_html(out)
    from .final_dashboard import build as build_dashboard       # offline dashboard from the same JSON files
    build_dashboard()
    return out


def write_html(out: list[dict]) -> None:
    cards = ""
    for e in out:
        warn = " warn" if e["id"] in ("peak_vs_capacity", "capacity_by_type_stacked") else ""
        cav = "".join(f"<li>{html.escape(c)}</li>" for c in e["caveats"])
        cards += (f'<figure class="card{warn}">{embed_img(FINAL / e["png"], e["title"])}'
                  f'<figcaption><div class="step">{html.escape(e["story_step"])}<span class="chip">{e["type"]}</span></div>'
                  f'<b>{html.escape(e["title"])}</b><p>{html.escape(e["takeaway"])}</p>'
                  f'<p class="why"><b>Why here:</b> {html.escape(e["reason"])}</p>'
                  f'<details><summary>Read with care</summary><ul>{cav}</ul></details></figcaption></figure>')
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>STEG consumption story</title><style>
:root{{--bg:#fcfcfb;--card:#fff;--ink:#0b0b0b;--ink2:#52514e;--line:#e4e3df;--accent:#1d5fd6;--warn:#b86b00}}
@media (prefers-color-scheme:dark){{:root{{--bg:#1a1a19;--card:#222221;--ink:#f0efec;--ink2:#c3c2b7;--line:#383835;--accent:#6ea2f5;--warn:#f2b24c}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 "Segoe UI",system-ui,sans-serif}} main,header{{max-width:1100px;margin:auto;padding:0 16px}} header{{padding-top:22px}}
h1{{margin:0 0 4px;font-size:23px}} .sub{{color:var(--ink2);margin-bottom:18px}} .card{{margin:0 0 22px;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}}
.card.warn{{border-color:var(--warn)}} .card img{{width:100%;display:block;background:#fff}} figcaption{{padding:12px 16px 14px}}
.step{{display:flex;gap:8px;align-items:center;font-weight:700;color:var(--accent);margin-bottom:2px}} .chip{{font-size:12px;font-weight:400;border:1px solid var(--line);border-radius:99px;padding:1px 8px;color:var(--ink2)}}
p{{margin:5px 0 0;color:var(--ink2);font-size:14px}} .why{{color:var(--ink)}} details{{margin-top:8px;color:var(--ink2);font-size:13px}} .warn summary{{color:var(--warn);font-weight:600}} {ZOOM_CSS}
</style></head><body><header><h1>STEG electricity consumption: how much, who, how fast, and can supply keep up?</h1>
<div class="sub">{len(out)} charts in story order. Source: STEG annual reports 2005-2025.</div></header><main>{cards}</main>{ZOOM_JS}</body></html>"""
    (FINAL / "final.html").write_text(doc, encoding="utf-8")


if __name__ == "__main__":
    out = build()
    print(f"{len(out)} charts -> {FINAL}")
    for e in out: print(f"  {e['order']}. {e['id']} ({e['type']}) - {e['story_step']}")
