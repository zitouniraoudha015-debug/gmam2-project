"""Final selection: 6 charts telling one story about STEG electricity consumption.   python -m analysis.kabil.final_charts

Copies PNG + JSON (originals untouched) to analysis/outputs/kabil/final/ in story order, writes final/index.json and final/final.html.
"""
from __future__ import annotations
import html, json, shutil
from .render import CHARTS, KABIL_OUT

FINAL = KABIL_OUT / "final"

# (id, story step, why this chart)
STORY = [
    ("sales_total_trend", "1. How much?",
     "Opens the story: sales more than doubled, 8,160 to 17,526 GWh (+3.1%/yr). The domestic series is complete 2000-2025; the published total (incl. exports and fraud adjustments) overlays it where available."),
    ("sales_voltage_donut_2025", "2. Who consumes? (voltage)",
     "Latest-year split of the 17,526 GWh: households (low voltage) 52%, medium 41%, high 8%. One year of data, so no gaps or definition issues."),
    ("sector_ranked_bar", "3. Who consumes? (industry and services)",
     "Inside medium and high voltage: building materials lead, then miscellaneous industry, services and water pumping. 2020 table, total checked against HT+MT sales (7,537 GWh)."),
    ("sales_growth_heatmap", "4. How fast does it grow?",
     "Year-over-year growth by voltage level: steady growth most years, the 2020 drop (BT -4.1%, MT -8.6%) and volatile high voltage. Years without a consecutive previous year are not shown."),
    ("peak_vs_capacity", "5. Does supply keep up?",
     "Peak demand tripled to 4,837 MW while installed capacity reached 6,155 MW. CAUTION: the capacity line changes definition (gross to net) between 2015 and 2019, so compare only within each segment. The peak line is consistent."),
    ("generation_mix_donut_2025", "6. What supplies it?",
     "Closes the story: 75% of the 19,510 GWh comes from combined-cycle plants, 21% from gas turbines, and wind + hydro + solar only 1.6%. Single-year share, no gaps."),
]


def build() -> list[dict]:
    meta = {e["id"]: e for e in json.loads((CHARTS / "index.json").read_text(encoding="utf-8"))}
    FINAL.mkdir(parents=True, exist_ok=True)
    for old in FINAL.glob("*"):
        if old.is_file(): old.unlink()
    out = []
    for n, (cid, step, why) in enumerate(STORY, 1):
        assert cid in meta, cid
        for ext in ("json", "png"): shutil.copy2(CHARTS / f"{cid}.{ext}", FINAL / f"{cid}.{ext}")
        c = json.loads((CHARTS / f"{cid}.json").read_text(encoding="utf-8"))
        out.append(dict(order=n, id=cid, file=f"{cid}.json", png=f"{cid}.png", title=c["title"], type=c["type"], section=c["section"],
                        story_step=step, takeaway=c["takeaway"], reason=why, caveats=c["caveats"]))
    (FINAL / "index.json").write_text(json.dumps(dict(note="Final selection: 6 charts in story order (how much, who, growth, supply vs demand).", charts=out),
                                                  indent=1, ensure_ascii=False), encoding="utf-8")
    write_html(out)
    return out


def write_html(out: list[dict]) -> None:
    cards = ""
    for e in out:
        warn = " warn" if e["id"] == "peak_vs_capacity" else ""
        cav = "".join(f"<li>{html.escape(c)}</li>" for c in e["caveats"])
        cards += (f'<figure class="card{warn}"><a href="{e["png"]}" target="_blank"><img src="{e["png"]}" alt="{html.escape(e["title"])}"></a>'
                  f'<figcaption><div class="step">{html.escape(e["story_step"])}<span class="chip">{e["type"]}</span></div>'
                  f'<b>{html.escape(e["title"])}</b><p>{html.escape(e["takeaway"])}</p>'
                  f'<p class="why"><b>Why here:</b> {html.escape(e["reason"])}</p>'
                  f'<details><summary>Read with care</summary><ul>{cav}</ul></details></figcaption></figure>')
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>STEG consumption story</title><style>
:root{{--bg:#fcfcfb;--card:#fff;--ink:#0b0b0b;--ink2:#52514e;--line:#e4e3df;--accent:#2a78d6;--warn:#b86b00}}
@media (prefers-color-scheme:dark){{:root{{--bg:#1a1a19;--card:#222221;--ink:#f0efec;--ink2:#c3c2b7;--line:#383835;--accent:#3987e5;--warn:#f2b24c}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,Segoe UI,sans-serif}} main,header{{max-width:1100px;margin:auto;padding:0 16px}} header{{padding-top:22px}}
h1{{margin:0 0 4px;font-size:23px}} .sub{{color:var(--ink2);margin-bottom:18px}} .card{{margin:0 0 22px;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}}
.card.warn{{border-color:var(--warn)}} .card img{{width:100%;display:block;background:#fcfcfb}} figcaption{{padding:12px 16px 14px}}
.step{{display:flex;gap:8px;align-items:center;font-weight:700;color:var(--accent);margin-bottom:2px}} .chip{{font-size:12px;font-weight:400;border:1px solid var(--line);border-radius:99px;padding:1px 8px;color:var(--ink2)}}
p{{margin:5px 0 0;color:var(--ink2);font-size:14px}} .why{{color:var(--ink)}} details{{margin-top:8px;color:var(--ink2);font-size:13px}} .warn summary{{color:var(--warn);font-weight:600}}
</style></head><body><header><h1>STEG electricity consumption: how much, who, how fast, and can supply keep up?</h1>
<div class="sub">Six charts in story order. Source: STEG annual reports 2005-2025.</div></header><main>{cards}</main></body></html>"""
    (FINAL / "final.html").write_text(doc, encoding="utf-8")


if __name__ == "__main__":
    out = build()
    print(f"{len(out)} charts -> {FINAL}")
    for e in out: print(f"  {e['order']}. {e['id']} ({e['type']}) - {e['story_step']}")
