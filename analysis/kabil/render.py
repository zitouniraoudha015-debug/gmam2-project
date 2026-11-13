"""Chart output for the kabil analyses: one spec -> <id>.json (website schema) + <id>.png, plus gallery.html.

JSON schema = the one already used by analysis/build_charts.py:
    id, type, section, title, takeaway, x{label,unit,values}, series[{name,unit,group,values}], annotations, source, caveats
Types added here (same top-level fields):
    stacked_area, stacked_bar, hbar     x = categories/years, series = one entry per stack / one entry
    donut, pie                          x.values = slice labels, series[0].values = slice values, "year" = snapshot year
    heatmap                             x = columns, "y" = {label, values: rows}, series[0].values = matrix rows x columns,
                                        "scale" = "sequential" | "diverging"
Pure functions; no web framework.
"""
from __future__ import annotations
import base64, html, json, math, pathlib, textwrap
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from .clean import OUT as KABIL_OUT

CHARTS = KABIL_OUT / "charts"
# dataviz reference palette (light mode), fixed hue order, never cycled; neutral for "Other"
CAT = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
OTHER = "#9a9a94"
SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
SEQ = LinearSegmentedColormap.from_list("seq", ["#cde2fb", "#86b6ef", "#2a78d6", "#1c5cab", "#0d366b"])
DIV = LinearSegmentedColormap.from_list("div", ["#2a78d6", "#f0efec", "#e34948"])

plt.rcParams.update({"font.size": 10, "axes.facecolor": SURFACE, "figure.facecolor": SURFACE, "text.color": INK,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "axes.edgecolor": GRID,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": .7, "axes.axisbelow": True, "font.family": "DejaVu Sans"})


def _num(v):
    if v is None: return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return v
    return None if (math.isnan(f) or math.isinf(f)) else round(f, 4)


def _clean(vals):
    return [[_num(c) for c in r] if isinstance(r, (list, tuple, np.ndarray)) else _num(r) for r in vals]


def fmt(v: float, unit: str = "") -> str:
    a = abs(v)
    if float(v).is_integer():
        return f"{v:,.0f} {unit}".strip()
    s = f"{v:,.0f}" if a >= 100 else (f"{v:,.1f}" if a >= 10 else f"{v:,.2f}")
    return f"{s} {unit}".strip()


def make_spec(id, type, section, title, takeaway, x, series, source, caveats=(), annotations=(), **extra) -> dict:
    """Build a spec with the website schema.  x = dict(label, unit, values).  series = list of dict(name, unit, values, [group])."""
    for s in series:
        s["values"] = _clean(s["values"]); s.setdefault("group", s["name"].lower().replace(" ", "_")[:24])
    x = dict(x, values=[int(v) if isinstance(v, (np.integer,)) else v for v in x["values"]])
    spec = dict(id=id, type=type, section=section, title=title, takeaway=takeaway, x=x, series=series,
                annotations=list(annotations), source=source, caveats=list(caveats))
    spec.update(extra)
    return spec


# ------------------------------------------------------------------ drawing
def _colors(n: int, names=None):
    out = []
    for i in range(n):
        out.append(OTHER if (names is not None and names[i].lower().startswith("other")) else CAT[i % len(CAT)])
    return out


def _head(fig, ax, spec):
    fig.suptitle(spec["title"], x=0.01, y=0.985, ha="left", fontsize=14, fontweight="bold")
    fig.text(0.01, 0.915, textwrap.fill(spec["takeaway"], 105), ha="left", va="top", fontsize=9.5, color=INK2)


def _foot(fig, spec):
    note = "Source: " + spec["source"] + (" | " + " ".join(spec["caveats"][:1]) if spec["caveats"] else "")
    fig.text(0.01, 0.012, textwrap.shorten(note, 150), fontsize=7.5, color=INK2, ha="left")


def _legend(ax, handles=None, n=0, loc="best", labels=None):
    """Legend above the plot, left-aligned (never over marks); only for 2+ series."""
    if n >= 2:
        h, l = (handles, labels) if handles else ax.get_legend_handles_labels()
        ax.legend(h, l, frameon=False, fontsize=8.5, loc="lower left", bbox_to_anchor=(0, 1.01), ncol=min(len(l), 4), labelcolor=INK2, columnspacing=1.6, handlelength=1.4)


def _draw(spec, path):
    t, xs, ss = spec["type"], spec["x"]["values"], spec["series"]
    fig = plt.figure(figsize=(10, 5.8))
    ax = fig.add_axes([0.075, 0.12, 0.89, 0.64])
    names = [s["name"] for s in ss]
    cols = [s.get("color") or c for s, c in zip(ss, _colors(len(ss), names))]
    unit = ss[0]["unit"] if ss else ""
    arr = lambda s: np.array([np.nan if v is None else v for v in s["values"]], dtype=float)
    if t == "line":
        if spec["x"].get("unit") == "year" and xs and all(isinstance(v, int) for v in xs):
            full = list(range(min(xs), max(xs) + 1))                       # break the line at years with no data
            pos = {v: i for i, v in enumerate(xs)}
            for s in ss:
                a0 = arr(s); s["_plot"] = np.array([a0[pos[y]] if y in pos else np.nan for y in full])
            xs = full
        for s, c in zip(ss, cols):
            ax.plot(xs, s.get("_plot", arr(s)), color=c, lw=2, marker="o", ms=3.5, label=s["name"], solid_capstyle="round")
        ax.set_ylabel(unit)
        ymin = min(np.nanmin(s.get("_plot", arr(s))) for s in ss)
        if ymin >= 0 and spec.get("zero", True): ax.set_ylim(0, None)
        lastv = [next((v_ for v_ in s.get("_plot", arr(s))[::-1] if not np.isnan(v_)), np.nan) for s in ss]
        span = (np.nanmax([np.nanmax(s.get("_plot", arr(s))) for s in ss]) - ymin) or 1
        sep = all(abs(a_ - b_) > 0.06 * span for i_, a_ in enumerate(lastv) for b_ in lastv[i_ + 1:])
        if 2 <= len(ss) <= 4 and sep:
            for s, c in zip(ss, cols):
                a = s.get("_plot", arr(s)); i = np.where(~np.isnan(a))[0]
                if len(i) and len(s["name"]) <= 26: ax.annotate(s["name"], (xs[i[-1]], a[i[-1]]), xytext=(5, 0), textcoords="offset points", color=INK, fontsize=8, va="center")
            ax.margins(x=.2)
        _legend(ax, n=len(ss), loc="upper left")
    elif t in ("stacked_area", "stacked_bar"):
        data = np.vstack([np.nan_to_num(arr(s)) for s in ss])
        if t == "stacked_area":
            ax.stackplot(xs, data, colors=cols, labels=names, edgecolor=SURFACE, linewidth=.8)
        else:
            idx = np.arange(len(xs)); bottom = np.zeros(len(xs))
            for d, c, n in zip(data, cols, names):
                ax.bar(idx, d, bottom=bottom, color=c, label=n, width=.72, edgecolor=SURFACE, linewidth=.8); bottom += d
            ax.set_xticks(idx); ax.set_xticklabels(xs, rotation=45 if len(xs) > 10 else 0, ha="right" if len(xs) > 10 else "center")
        ax.set_ylabel(unit)
        _legend(ax, n=len(ss))
        if spec.get("percent"): ax.set_ylim(0, 100)
    elif t == "bar":
        n = len(ss); idx = np.arange(len(xs)); w = .8 / n
        for k, (s, c) in enumerate(zip(ss, cols)):
            a = arr(s)
            bars = ax.bar(idx + (k - (n - 1) / 2) * w, np.nan_to_num(a), w * .92, color=s.get("colors") or c, label=s["name"],
                          edgecolor=SURFACE, linewidth=.8)
            if len(xs) <= 14 and n <= 2:
                for r, v in zip(bars, a):
                    if not np.isnan(v): ax.annotate(fmt(v), (r.get_x() + r.get_width() / 2, v), xytext=(0, 3), textcoords="offset points", ha="center", fontsize=7.5, color=INK)
        ax.set_xticks(idx); ax.set_xticklabels([str(v) for v in xs], rotation=45 if len(xs) > 8 else 0, ha="right" if len(xs) > 8 else "center", fontsize=8.5)
        ax.set_ylabel(unit); ax.grid(axis="x", visible=False)
        if min(np.nanmin(arr(s)) for s in ss) < 0: ax.axhline(0, color=INK2, lw=.8)
        _legend(ax, n=n, loc="upper left")
    elif t == "hbar":
        a = arr(ss[0]); order = np.argsort(a)
        lab = [textwrap.shorten(str(xs[i]), 46) for i in order]
        ax.barh(lab, a[order], color=CAT[0], height=.68, edgecolor=SURFACE)
        for y, v in enumerate(a[order]): ax.annotate(fmt(v), (v, y), xytext=(4, 0), textcoords="offset points", va="center", fontsize=8, color=INK)
        ax.set_xlabel(unit); ax.grid(axis="y", visible=False); ax.margins(x=.12)
        ax.figure.axes[0].set_position([0.3, 0.12, 0.66, 0.68])
    elif t in ("donut", "pie"):
        ax.set_axis_off(); ax.set_position([0.04, 0.06, 0.5, 0.78])
        v = arr(ss[0]); tot = np.nansum(v)
        wedges, _ = ax.pie(v, colors=_colors(len(xs), [str(a) for a in xs]), startangle=90, counterclock=False,
                           wedgeprops=dict(width=.42 if t == "donut" else 1, edgecolor=SURFACE, linewidth=2))
        ax.set_aspect("equal")
        if t == "donut":
            ax.text(0, 0, f"{spec.get('year', '')}", ha="center", va="center", fontsize=15, fontweight="bold", color=INK)
        # label list on the right: swatch + name + value + share (identity never by colour alone)
        for k, (n_, val) in enumerate(zip(xs, v)):
            y = 0.74 - k * 0.095
            fig.patches.append(plt.Rectangle((0.58, y - .012), .018, .03, transform=fig.transFigure, color=_colors(len(xs), [str(a) for a in xs])[k]))
            fig.text(0.61, y, f"{textwrap.shorten(str(n_), 38)}", fontsize=9.5, color=INK, va="center")
            fig.text(0.96, y, f"{fmt(val, ss[0]['unit'])}  ({val / tot * 100:.1f}%)", fontsize=9, color=INK2, va="center", ha="right")
    elif t == "heatmap":
        M = np.array([[np.nan if c is None else c for c in r] for r in ss[0]["values"]], dtype=float)
        rows = spec["y"]["values"]
        div = spec.get("scale") == "diverging"
        lim = np.nanpercentile(np.abs(M), 95) if div else None
        im = ax.imshow(M, aspect="auto", cmap=DIV if div else SEQ, vmin=-lim if div else None, vmax=lim if div else None, interpolation="nearest")
        ax.set_xticks(range(len(xs))); ax.set_xticklabels([str(v) for v in xs], rotation=90 if len(xs) > 14 else 0, fontsize=8)
        ax.set_yticks(range(len(rows))); ax.set_yticklabels([textwrap.shorten(str(r), 40) for r in rows], fontsize=8.5)
        ax.grid(False); ax.set_position([0.3, 0.14, 0.62, 0.66])
        cb = fig.colorbar(im, ax=ax, fraction=.03, pad=.02); cb.set_label(ss[0]["unit"], fontsize=8.5); cb.outline.set_visible(False)
        if M.size <= 150:
            for i in range(M.shape[0]):
                for j in range(M.shape[1]):
                    if not np.isnan(M[i, j]):
                        dark = (abs(M[i, j]) > lim * .6) if div else (M[i, j] > np.nanmin(M) + .55 * (np.nanmax(M) - np.nanmin(M)))
                        ax.text(j, i, f"{M[i, j]:,.1f}" if abs(M[i, j]) < 100 else f"{M[i, j]:,.0f}", ha="center", va="center", fontsize=7, color="white" if dark else INK)
    if t in ("line", "bar", "stacked_area") and spec["x"].get("unit") == "year":
        try: ax.set_xticks([x for x in xs if x % (1 if len(xs) <= 14 else 2 if len(xs) <= 28 else 5) == 0]) if t != "bar" else None
        except Exception: pass
    if t in ("line", "stacked_area") and spec["x"].get("unit") == "year": ax.set_xlabel("")
    for an in spec.get("annotations", []):
        if t == "line" and an.get("x") in xs:
            ax.annotate(an["text"], (an["x"], an["y"]), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=8.5, fontweight="bold", color=INK)
    if t in ("donut", "pie", "heatmap"): pass
    _head(fig, ax, spec); _foot(fig, spec)
    fig.savefig(path, dpi=130, facecolor=SURFACE)
    plt.close(fig)


def emit(spec: dict, batch: str = "") -> dict:
    """Write <id>.json and <id>.png.  Returns the index entry."""
    CHARTS.mkdir(parents=True, exist_ok=True)
    spec = dict(spec)
    (CHARTS / f"{spec['id']}.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    _draw(spec, CHARTS / f"{spec['id']}.png")
    return dict(id=spec["id"], file=f"{spec['id']}.json", png=f"{spec['id']}.png", title=spec["title"], type=spec["type"],
                section=spec["section"], takeaway=spec["takeaway"], batch=batch)


def embed_img(path, alt: str) -> str:
    """<img> with the PNG embedded as base64, so the HTML page works without the image files."""
    b64 = base64.b64encode(pathlib.Path(path).read_bytes()).decode("ascii")
    return f'<img class="zoom" src="data:image/png;base64,{b64}" alt="{html.escape(alt)}">'


# click an image to see it full size (replaces links to image files, which would break when the files are deleted)
ZOOM_CSS = ".zoom{cursor:zoom-in}#lb{position:fixed;inset:0;background:rgba(0,0,0,.85);display:none;align-items:center;justify-content:center;z-index:9;cursor:zoom-out}#lb img{max-width:96vw;max-height:96vh;background:#fcfcfb}"
ZOOM_JS = ('<div id="lb"><img alt=""></div><script>(function(){var lb=document.getElementById("lb"),im=lb.firstChild;'
           'document.addEventListener("click",function(e){if(e.target.classList&&e.target.classList.contains("zoom")){im.src=e.target.src;lb.style.display="flex"}'
           'else if(lb.contains(e.target)){lb.style.display="none"}});})();</script>')


def write_index(entries: list[dict]) -> None:
    """Merge entries into charts/index.json (by id) and rebuild gallery.html."""
    CHARTS.mkdir(parents=True, exist_ok=True)
    p = CHARTS / "index.json"
    old = {e["id"]: e for e in (json.loads(p.read_text(encoding="utf-8")) if p.exists() else [])}
    batch = entries[0]["batch"] if entries else None
    keep = {e["id"] for e in entries}
    for i, e in list(old.items()):                      # prune charts this batch no longer produces (stale JSON/PNG)
        if batch and e.get("batch") == batch and i not in keep:
            for ext in ("json", "png"): (CHARTS / f"{i}.{ext}").unlink(missing_ok=True)
            del old[i]
    for e in entries: old[e["id"]] = e
    allv = sorted(old.values(), key=lambda e: (e.get("batch", ""), e["section"], e["id"]))
    p.write_text(json.dumps(allv, indent=1, ensure_ascii=False), encoding="utf-8")
    build_gallery(allv)


def build_gallery(entries: list[dict]) -> None:
    sections = sorted({e["section"] for e in entries})
    cards = "\n".join(
        f'<figure class="card" data-section="{html.escape(e["section"])}" data-type="{e["type"]}">'
        f'{embed_img(CHARTS / e["png"], e["title"])}'
        f'<figcaption><span class="num">#{i + 1}</span> <b>{html.escape(e["title"])}</b>'
        f'<div class="meta"><span class="chip">{e["type"]}</span><span class="chip">{html.escape(e["section"])}</span><code>{e["id"]}</code></div>'
        f'<p>{html.escape(e["takeaway"])}</p></figcaption></figure>' for i, e in enumerate(entries))
    chips = "".join(f'<button data-f="{html.escape(s)}">{html.escape(s)}</button>' for s in sections)
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>STEG charts gallery</title><style>
:root{{--bg:#fcfcfb;--card:#fff;--ink:#0b0b0b;--ink2:#52514e;--line:#e4e3df;--accent:#2a78d6}}
@media (prefers-color-scheme:dark){{:root{{--bg:#1a1a19;--card:#222221;--ink:#f0efec;--ink2:#c3c2b7;--line:#383835;--accent:#3987e5}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 system-ui,Segoe UI,sans-serif}}
header{{padding:20px 16px 8px;max-width:1500px;margin:auto}} h1{{margin:0 0 4px;font-size:22px}} .sub{{color:var(--ink2)}}
nav{{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}} nav button{{border:1px solid var(--line);background:var(--card);color:var(--ink);padding:5px 11px;border-radius:99px;cursor:pointer}}
nav button.on{{background:var(--accent);color:#fff;border-color:var(--accent)}}
main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,560px),1fr));gap:16px;max-width:1500px;margin:auto;padding:12px 16px 40px}}
.card{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}} .card img{{width:100%;display:block;background:#fcfcfb}}
figcaption{{padding:10px 14px 14px}} .num{{color:var(--ink2)}} .meta{{margin:6px 0;display:flex;flex-wrap:wrap;gap:6px;align-items:center}}
.chip{{font-size:12px;border:1px solid var(--line);border-radius:99px;padding:1px 8px;color:var(--ink2)}} code{{font-size:12px;color:var(--ink2)}} p{{margin:4px 0 0;color:var(--ink2);font-size:13.5px}} {ZOOM_CSS}
</style></head><body><header><h1>STEG charts gallery ({len(entries)} charts)</h1>
<div class="sub">Click an image for full size. Note the number or id of the charts you want to keep.</div>
<nav><button class="on" data-f="">All</button>{chips}</nav></header><main>{cards}</main>
<script>document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>{{document.querySelectorAll('nav button').forEach(x=>x.classList.remove('on'));b.classList.add('on');
document.querySelectorAll('.card').forEach(c=>c.style.display=(!b.dataset.f||c.dataset.section===b.dataset.f)?'':'none')}})</script>{ZOOM_JS}</body></html>"""
    (KABIL_OUT / "gallery.html").write_text(doc, encoding="utf-8")
