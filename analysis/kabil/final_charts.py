"""Final selection: 6 charts telling one story about STEG electricity consumption.   python -m analysis.kabil.final_charts

Needs charts/ (run `python -m analysis.kabil.run_all` first; charts/ is git-ignored and can be deleted afterwards).
Writes analysis/outputs/kabil/final/: for each chart a PNG (modern style, final_style.py) and its JSON spec, plus index.json and
final.html (images embedded).  The growth chart is built here from the data; the other five specs are copied from charts/.
"""
from __future__ import annotations
import html, json, shutil, sys
import pandas as pd
from . import series as S, final_style as F
from .render import CHARTS, KABIL_OUT, ZOOM_CSS, ZOOM_JS, embed_img, make_spec

FINAL = KABIL_OUT / "final"
SRC = "STEG annual reports 2005-2025 (data/kabil)"
G = "GWh"

# (id, story step, why this chart)
STORY = [
    ("sales_total_trend", "1. How much?",
     "Opens the story: sales more than doubled, 8,160 to 17,526 GWh (+3.1%/yr). The domestic series is complete 2000-2025; the published total (incl. exports and fraud adjustments) overlays it where available."),
    ("sales_voltage_donut_2025", "2. Who consumes? (voltage)",
     "Latest-year split of the 17,526 GWh: households (low voltage) 52%, medium 41%, high 8%. One year of data, so no gaps or definition issues."),
    ("sector_ranked_bar", "3. Who consumes? (industry and services)",
     "Inside medium and high voltage: building materials lead, then miscellaneous industry, services and water pumping. 2020 table, total checked against HT+MT sales (7,537 GWh)."),
    ("sales_growth_by_period", "4. How fast does it grow?",
     "Average yearly growth by period and voltage level: growth slows from 4.8% to 2.6% to 1.1% a year, with high voltage flat or falling. Endpoints are years with data for all three levels, so no gaps."),
    ("peak_vs_capacity", "5. Does supply keep up?",
     "Peak demand tripled to 4,837 MW while installed capacity reached 6,155 MW. CAUTION: the capacity line changes definition (gross to net) between 2015 and 2019 (marked on the chart), so compare capacity only within each segment. The peak line is consistent."),
    ("generation_mix_donut_2025", "6. What supplies it?",
     "Closes the story: 75% of the 19,510 GWh comes from combined-cycle plants, 21% from gas turbines, and wind + hydro + solar only 1.6%. Single-year share, no gaps."),
]


# ------------------------------------------------------------------ the growth chart (built from the data)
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


# ------------------------------------------------------------------ per-chart drawing (all in final_style)
def draw(cid: str, spec: dict, out) -> None:
    P = F.PAL
    if cid == "sales_total_trend":
        # spec order: [Published total, BT+MT+HT (domestic)]; domestic = main story (blue, on top), published total = orange behind it
        F.draw_line(spec, out, colors=[P[1], P[0]], styles=[dict(lw=2.6, ms=11, z=2), dict(lw=4.0, ms=6.8, z=4)], legend_order=[1, 0],
                    note="BT+MT+HT excludes exports and fraud / pro-rata adjustments; the published total is only available for 2000–2015, 2019–2020 and 2024–2025.")
    elif cid == "sales_voltage_donut_2025":
        F.draw_donut(spec, out, labels=["Low voltage (BT)", "Medium voltage (MT)", "High voltage (HT)"],
                     note="Domestic network sales only (BT + MT + HT); exports and fraud adjustments are not included.")
    elif cid == "sector_ranked_bar":
        F.draw_hbar(spec, out, note="Source table 'HT-MT sales by sector' covers high and medium voltage together (2020: HT 1,178 + MT 6,359 = 7,537 GWh, the sum of these 13 sectors).")
    elif cid == "sales_growth_by_period":
        F.draw_grouped_bars(spec, out, colors=[P[0], P[1], P[2], F.INK2], nd=1,
                            note="Compound average yearly growth between the first and last year of each period. The 2019–2025 period includes the 2020 fall (BT −4.1%, MT −8.6%).")
    elif cid == "peak_vs_capacity":
        F.draw_line(spec, out, colors=[P[0], P[1]], styles=[dict(lw=4.0, ms=6.8, z=4), dict(lw=3.4, ms=9, z=3)], vline=(2017, "Capacity definition changes\n(gross → net)"),
                    note="Installed capacity is 'gross' in the 2002–2015 tables and 'net' from 2019, so compare it only within each segment (e.g. STEG steam plants 1,040 → 660 MW). The peak series is consistent.")
    elif cid == "generation_mix_donut_2025":
        F.draw_donut(spec, out, labels=["Combined cycle", "Steam plants", "Gas turbines", "Hydro", "Wind", "Solar"],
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
    for old in FINAL.glob("*"):
        if old.is_file(): old.unlink()
    out = []
    for n, (cid, step, why) in enumerate(STORY, 1):
        if cid == "sales_growth_by_period":
            spec = growth_spec()
            (FINAL / f"{cid}.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False, allow_nan=False), encoding="utf-8")
        else:
            shutil.copy2(CHARTS / f"{cid}.json", FINAL / f"{cid}.json")           # spec identical to the one in the 63-chart set
            spec = json.loads((FINAL / f"{cid}.json").read_text(encoding="utf-8"))
        draw(cid, spec, FINAL / f"{cid}.png")
        validate(spec, FINAL / f"{cid}.png")
        out.append(dict(order=n, id=cid, file=f"{cid}.json", png=f"{cid}.png", title=spec["title"], type=spec["type"], section=spec["section"],
                        story_step=step, takeaway=spec["takeaway"], reason=why, caveats=spec["caveats"]))
    (FINAL / "index.json").write_text(json.dumps(dict(note="Final selection: 6 charts in story order (how much, who, growth, supply vs demand, supply mix).", charts=out),
                                                  indent=1, ensure_ascii=False), encoding="utf-8")
    write_html(out)
    return out


def write_html(out: list[dict]) -> None:
    cards = ""
    for e in out:
        warn = " warn" if e["id"] == "peak_vs_capacity" else ""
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
<div class="sub">Six charts in story order. Source: STEG annual reports 2005-2025.</div></header><main>{cards}</main>{ZOOM_JS}</body></html>"""
    (FINAL / "final.html").write_text(doc, encoding="utf-8")


if __name__ == "__main__":
    out = build()
    print(f"{len(out)} charts -> {FINAL}")
    for e in out: print(f"  {e['order']}. {e['id']} ({e['type']}) - {e['story_step']}")
