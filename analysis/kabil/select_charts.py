"""Selection of the best charts (top 5 per section, overall top 10 'must-show').   python -m analysis.kabil.select_charts

Copies the chosen PNG + JSON (originals untouched) to analysis/outputs/kabil/selected/, writes selected/index.json
(ranked per section) and selected/selected.html.  Criteria: clear and important story, few gaps and no unresolved
definition-change caveat, readable/clean, variety inside the section.
"""
from __future__ import annotations
import html, json, shutil
from .render import CHARTS, KABIL_OUT

SEL = KABIL_OUT / "selected"

# section -> ordered list of (chart id, one-line reason).  Order = rank inside the section.
PICKS: dict[str, list[tuple[str, str]]] = {
    "Sales": [
        ("sales_total_trend", "The headline: sales more than doubled (+3.1%/yr); published total and domestic sum overlap, and the 2020 dip is visible."),
        ("sales_by_voltage_stacked", "Shows who drives growth: low voltage (households) overtakes medium voltage; 24 years (2011-12 omitted, no MT data), no definition issues."),
        ("sales_growth_heatmap", "Different angle (yearly growth): BT and MT both fall in 2016, 2020 and 2024, 2020 being the deepest (-4.1% / -8.6%); HT is the most volatile."),
        ("sector_ranked_bar", "Who consumes in industry and services (2020, 13 sectors); clean ranked bars, total verified against HT+MT."),
        ("sales_voltage_donut_2025", "Simple latest-year split of 17,526 GWh (52/41/8%); the donut you asked for, readable at a glance."),
    ],
    "Customers": [
        ("customers_bt_trend", "Clearest customer story: 2.2 to 4.6 million low-voltage customers, 26 years without gaps."),
        ("bt_sales_per_customer", "Turns sales and customers into consumption per household (+30% in 25 years); complete series, different message from the trend."),
        ("customers_mt_ht_bar", "Shows the medium/high-voltage customers that the BT chart hides (16.8k to 22k MT); only 7 years, so ranked last."),
    ],
    "Supply": [
        ("peak_vs_capacity", "Core adequacy story: peak tripled to 4,837 MW while capacity reached 6,155 MW; peak series is complete, capacity comes in report windows."),
        ("reserve_margin", "Reads the previous chart directly: the margin over the peak shrank from 56% to 27% (bars, report years only)."),
        ("generation_mix_donut_2025", "How electricity is made today: 75% combined cycle, only 1.6% wind/hydro/solar; single-year share, so no gaps."),
        ("capacity_by_type_stacked", "How the park changed 2002-2025 (combined cycle, gas turbines, then wind and solar); 14 report years, STEG plants only."),
        ("capacity_mix_donut_2025", "Capacity view of the mix (42% combined cycle, 41% gas turbines) to contrast with the generation donut."),
    ],
    "Gas": [
        ("gas_use_by_user", "Power plants take about 61% of gas in 2015; shows the electricity-gas link; consistent definition inside 2001-2015 (gaps 2006-08, 2011-14)."),
        ("gas_customers_low_pressure", "Clean 26-year series: households on gas grew from 121 thousand to 1.09 million."),
        ("gas_sector_donut_2020", "Where customer gas goes (building materials 43%); table verified (sum 878 ktep); single-year, no gaps."),
        ("gas_supply_donut", "Key dependence story (77% Algerian gas in 2025). Flaw: legend text overlaps in the PNG (JSON is fine); ranked 4th for that reason."),
        ("gas_national_fields_2025", "Which national fields still produce (Miskar, Nawara first); readable ranked bars, single year."),
    ],
    "Energy": [
        ("powerplant_fuels_stacked", "Power plants run almost only on gas by 2010 (fuel oil nearly gone); clear fuel-switch story, 2003-2010 only (gaps 2006-07)."),
        ("energy_resources_vs_consumption", "National energy deficit of 543 ktep in 2005 (equals the report's own balance line); 3 consecutive years."),
        ("energy_resources_donut", "Primary resources 2005: crude oil 51%, gas 48%; simple share chart (2005 report only)."),
    ],
    "Prices": [
        ("price_index_vs_inflation_2010", "Most recent and complete (2010-2025, 16 points): BT prices stayed below inflation, MT prices rose to 273."),
        ("price_real_bt_mt_2010", "Same data in constant money: the BT price fell 18% in real terms while MT rose 34%; striking contrast."),
        ("price_yoy_growth_2010", "Yearly view: BT averaged 4.7%/yr vs 5.9% for consumer prices, with jumps in 2014 (+18.9%), 2019 and 2022."),
        ("price_index_vs_inflation_1990", "Long-run context 1990-2005 (16 consecutive years): electricity lagged consumer prices; own base (1990 = 100)."),
        ("price_index_vs_inflation_2000", "2000-2015 story: HT-MT electricity prices (328) outran inflation (176); separate base, BT series stops in 2013."),
    ],
    "Infrastructure": [
        ("gas_network_stacked", "Biggest build-out in the data: gas network x5 (4,371 to 21,959 km), 26 years without gaps."),
        ("distribution_lines_stacked", "Electric distribution grew from 126k to 200k km (+2.2%/yr); complete report years, simple stack."),
        ("energy_not_supplied_stacked", "Reliability story: energy not supplied roughly doubled 2008-2019, mostly from incidents; 9 report years."),
        ("hv_lines_by_voltage", "Transmission backbone nearly doubled (3,690 to 6,838 km); 400 kV only reported for 2019, 2020 and 2024 (caveat on the chart)."),
        ("connections_donut", "Who gets new connections in 2025 (urban 74%, rural 23%); latest-year share, 2 years of data."),
    ],
}
SECTION_ORDER = ["Sales", "Customers", "Supply", "Gas", "Energy", "Prices", "Infrastructure"]

# overall top 10, in order (rank 1 = show first)
MUST_SHOW = ["sales_total_trend", "peak_vs_capacity", "price_index_vs_inflation_2010", "sales_by_voltage_stacked", "generation_mix_donut_2025",
             "gas_use_by_user", "customers_bt_trend", "price_real_bt_mt_2010", "reserve_margin", "gas_network_stacked"]
MUST_WHY = {
    "sales_total_trend": "The single most important chart: demand growth and the 2020 dip.",
    "peak_vs_capacity": "Supply adequacy in one picture.",
    "price_index_vs_inflation_2010": "Tariffs against inflation, the policy question.",
    "sales_by_voltage_stacked": "Explains who is behind demand growth.",
    "generation_mix_donut_2025": "Today's electricity mix: gas-dominated, renewables small.",
    "gas_use_by_user": "Links gas and electricity: power plants are the main gas user.",
    "customers_bt_trend": "Simple, complete, easy to read: customer base doubled.",
    "price_real_bt_mt_2010": "Real-price view: BT fell, MT rose.",
    "reserve_margin": "Shrinking capacity margin, a key risk message.",
    "gas_network_stacked": "The most visible infrastructure growth.",
}


def build() -> list[dict]:
    meta = {e["id"]: e for e in json.loads((CHARTS / "index.json").read_text(encoding="utf-8"))}
    SEL.mkdir(parents=True, exist_ok=True)
    for old in SEL.glob("*"):                                  # rebuild cleanly; originals in charts/ are never touched
        if old.is_file(): old.unlink()
    out, seen = [], set()
    for sec in SECTION_ORDER:
        for rank, (cid, why) in enumerate(PICKS[sec], 1):
            assert cid in meta, f"unknown chart {cid}"
            assert meta[cid]["section"] == sec, f"{cid} belongs to {meta[cid]['section']}, not {sec}"
            assert cid not in seen, f"{cid} picked twice"
            seen.add(cid)
            for ext in ("json", "png"): shutil.copy2(CHARTS / f"{cid}.{ext}", SEL / f"{cid}.{ext}")
            m = meta[cid]
            out.append(dict(id=cid, file=f"{cid}.json", png=f"{cid}.png", title=m["title"], type=m["type"], section=sec, takeaway=m["takeaway"],
                            rank_in_section=rank, must_show=cid in MUST_SHOW, must_show_rank=(MUST_SHOW.index(cid) + 1) if cid in MUST_SHOW else None,
                            reason=why))
    assert all(c in seen for c in MUST_SHOW), "must-show chart is not in the selection"
    doc = dict(note="Ranked selection of kabil charts: sections in this order, charts ranked inside each section; must_show_rank 1-10 = overall top 10.",
               sections=SECTION_ORDER, charts=out)
    (SEL / "index.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")
    write_html(out)
    return out


def card(e: dict, badge: str) -> str:
    return (f'<figure class="card"><a href="{e["png"]}" target="_blank"><img loading="lazy" src="{e["png"]}" alt="{html.escape(e["title"])}"></a>'
            f'<figcaption><div class="top">{badge}<span class="chip">{e["type"]}</span><code>{e["id"]}</code></div>'
            f'<b>{html.escape(e["title"])}</b><p>{html.escape(e["takeaway"])}</p>'
            f'<p class="why"><b>Why chosen:</b> {html.escape(e["reason"])}</p></figcaption></figure>')


def write_html(out: list[dict]) -> None:
    by_id = {e["id"]: e for e in out}
    top = "\n".join(card(by_id[c], f'<span class="rank star">Must-show #{i}</span>') for i, c in enumerate(MUST_SHOW, 1))
    secs = ""
    for sec in SECTION_ORDER:
        cards = "\n".join(card(e, f'<span class="rank">#{e["rank_in_section"]} in {html.escape(sec)}</span>' + ('<span class="rank star">Must-show</span>' if e["must_show"] else ""))
                          for e in out if e["section"] == sec)
        secs += f'<section id="{sec}"><h2>{sec} <small>top {sum(1 for e in out if e["section"] == sec)}</small></h2><div class="grid">{cards}</div></section>'
    nav = "".join(f'<a href="#{s}">{s}</a>' for s in ["top10"] + SECTION_ORDER).replace("top10", "Must-show top 10", 1)
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>STEG selected charts</title><style>
:root{{--bg:#fcfcfb;--card:#fff;--ink:#0b0b0b;--ink2:#52514e;--line:#e4e3df;--accent:#2a78d6;--star:#b86b00}}
@media (prefers-color-scheme:dark){{:root{{--bg:#1a1a19;--card:#222221;--ink:#f0efec;--ink2:#c3c2b7;--line:#383835;--accent:#3987e5;--star:#f2b24c}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 system-ui,Segoe UI,sans-serif}}
header,section,.wrap{{max-width:1500px;margin:auto;padding:0 16px}} header{{padding-top:20px}} h1{{margin:0 0 4px;font-size:22px}} h2{{margin:28px 0 8px;font-size:19px}} h2 small{{color:var(--ink2);font-weight:400}}
.sub{{color:var(--ink2)}} nav{{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 4px}} nav a{{border:1px solid var(--line);background:var(--card);color:var(--ink);padding:5px 12px;border-radius:99px;text-decoration:none}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,560px),1fr));gap:16px}}
.card{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}} .card img{{width:100%;display:block;background:#fcfcfb}}
figcaption{{padding:10px 14px 14px}} .top{{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:4px}}
.rank{{font-size:12px;font-weight:600;border-radius:99px;padding:1px 9px;background:var(--accent);color:#fff}} .rank.star{{background:var(--star);color:#fff}}
.chip{{font-size:12px;border:1px solid var(--line);border-radius:99px;padding:1px 8px;color:var(--ink2)}} code{{font-size:12px;color:var(--ink2)}}
p{{margin:4px 0 0;color:var(--ink2);font-size:13.5px}} .why{{color:var(--ink)}}
</style></head><body><header><h1>STEG selected charts ({len(out)} of 63)</h1>
<div class="sub">Top charts per section, ranked, plus the overall must-show top 10. Ranking: clear and important story, few gaps and no unresolved definition change, readable, variety.</div>
<nav>{nav}</nav></header>
<section id="top10"><h2>Must-show top 10 <small>across all sections</small></h2><div class="grid">{top}</div></section>{secs}</body></html>"""
    (SEL / "selected.html").write_text(doc, encoding="utf-8")


if __name__ == "__main__":
    out = build()
    print(f"{len(out)} charts selected -> {SEL}")
    for sec in SECTION_ORDER:
        print(f"  {sec}: " + ", ".join(f"{e['rank_in_section']}.{e['id']}" for e in out if e["section"] == sec))
    print("  must-show:", ", ".join(MUST_SHOW))
