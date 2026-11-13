"""Modern, high-resolution style for the FINAL charts only (the 63-chart gallery keeps render.py's compact style).

Draws a chart from its JSON spec (same schema as charts/<id>.json) with:
  large bold title, grey subtitle (the takeaway), small grey note + source, generous white space, no top/right spines,
  light horizontal gridlines, thousands separators, legends above the plot (never over data), 200 dpi.
Pure functions, no web framework.
"""
from __future__ import annotations
import functools, textwrap
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from matplotlib import font_manager as _fm
_AVAIL = {f.name for f in _fm.fontManager.ttflist}
FONT = [f for f in ("Inter", "Segoe UI", "Helvetica Neue", "Arial") if f in _AVAIL] + ["DejaVu Sans"]   # first installed wins, DejaVu is bundled with matplotlib

# text and structure colours (dark enough to read: all >= 4.5:1 on white except the source note)
INK, INK2, MUTED, GRID, AXIS, FAINT = "#0f1420", "#374151", "#5f6b7a", "#e2e6ec", "#b5bdc9", "#7b8696"
# Colours. The colour follows the ENTITY, never its rank: the same source has the same colour in every final chart.
# All sets below were checked with the dataviz validate_palette.js (light mode):
#   generation sources (adjacent pairs in ring / stack order): lightness band, chroma, normal-vision >= 15 and colour-blind >= 8 PASS
#       (tightest neighbours: orange/magenta dE 15.7 normal / 14.7 colour-blind; blue/wind-green 25; blue/solar-amber 43). Hydro and solar
#       slices are often too thin to see, so the visible neighbours of the big blue slice (wind, steam) were also checked pairwise.
#       Amber solar is 2.1:1 on white (WARN), which is why every slice / series is also named in a label or list, never colour alone.
#   voltage levels (all pairs) and sector groups (all pairs): all PASS.
BLUE, ORANGE, GREEN, CYAN, VIOLET, MAGENTA, AMBER = "#1d5fd6", "#e8590c", "#0b8f63", "#0891b2", "#7048e8", "#c2255c", "#e8a400"
PAL = [BLUE, ORANGE, GREEN, CYAN, VIOLET, MAGENTA]
GEN_COLORS = {"Combined cycle": BLUE, "Steam plants": MAGENTA, "Gas turbines": ORANGE, "Hydro": VIOLET, "Wind": GREEN, "Solar": AMBER}   # ring / stack order
VOLT_COLORS = {"BT": BLUE, "MT": ORANGE, "HT": GREEN}
# Dashboard dark mode (validate_palette.js --mode dark): the colours above pass unchanged on a dark surface except amber, whose
# lightness is above the dark band; AMBER_DARK passes (all checks, 3:1 contrast). SLATE is the neutral "total" colour.
AMBER_DARK, SLATE, SLATE_DARK = "#c98500", "#374151", "#cbd5e1"
OTHER = "#8a93a1"
W, H, DPI = 11.5, 7.0, 200
M = 0.05          # left margin shared by title, subtitle, legend, y-axis label, note and source

RC = {"font.family": FONT, "font.size": 12, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
      "axes.edgecolor": AXIS, "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
      "axes.unicode_minus": False, "axes.grid": False, "axes.spines.top": False, "axes.spines.right": False}


def styled(fn):
    """Apply this style for the duration of one draw call, so another module's rcParams (e.g. render.py) can never override it."""
    @functools.wraps(fn)
    def wrapper(*a, **k):
        with plt.rc_context(RC):
            return fn(*a, **k)
    return wrapper


def num(v: float, nd: int = 0) -> str: return f"{v:,.{nd}f}"


def fit_text(fig, x: float, y: float, text: str, max_w: float, **kw):
    """Wrap `text` by its measured width (figure fraction), so it fits whichever font is installed."""
    r = fig.canvas.get_renderer()
    for width in range(160, 9, -2):
        t = fig.text(x, y, textwrap.fill(text, width), **kw)
        if t.get_window_extent(r).width / (W * DPI) <= max_w: return t
        t.remove()
    return fig.text(x, y, textwrap.fill(text, 10), **kw)


def frame(spec: dict, note: str | None = None):
    """Figure with the text hierarchy. Returns (fig, y_free) where y_free is the highest figure y available to the plot area."""
    fig = plt.figure(figsize=(W, H), dpi=DPI)
    fig.text(M, 0.955, spec["title"], fontsize=32, fontweight="bold", color=INK, va="top", ha="left")
    y_sub = 0.955 - 0.098
    t = fit_text(fig, M, y_sub, spec["takeaway"], 0.9, fontsize=15, color=INK2, va="top", ha="left", linespacing=1.45)
    y_free = y_sub - 0.046 * (t.get_text().count("\n") + 1) - 0.01
    if note:
        fit_text(fig, M, 0.068, note, 0.9, fontsize=10.5, color=MUTED, va="bottom", ha="left", linespacing=1.4)
    fig.text(M, 0.026, "Source: " + spec["source"].replace("2005-2025", "2005–2025"), fontsize=9.5, color=FAINT, va="bottom", ha="left")
    return fig, y_free


def check_bounds(fig, name: str):
    """Fail loudly if any visible text leaves the canvas (clipped title, legend, label...)."""
    fig.canvas.draw()                                   # legend/tick positions are only final after a draw pass
    r = fig.canvas.get_renderer(); w, h = fig.bbox.width, fig.bbox.height
    texts = list(fig.texts) + [t for ax in fig.axes for t in ax.texts] + [t for lg in fig.legends for t in lg.get_texts()]
    tick_texts = []
    for ax in fig.axes:
        for axis, (lo, hi) in ((ax.xaxis, sorted(ax.get_xlim())), (ax.yaxis, sorted(ax.get_ylim()))):
            for tick in axis.get_major_ticks():
                if lo - 1e-9 <= tick.get_loc() <= hi + 1e-9: tick_texts.append(tick.label1)
        texts += [ax.xaxis.label, ax.yaxis.label]
    texts += tick_texts
    for t in texts:
        if not t.get_visible() or not t.get_text().strip(): continue
        bb = t.get_window_extent(r)
        if bb.x0 < -2 or bb.y0 < -2 or bb.x1 > w + 2 or bb.y1 > h + 2:
            raise AssertionError(f"{name}: text leaves the canvas: {t.get_text()[:50]!r}")
    # figure-level texts (title, subtitle, notes, labels beside donuts) must not overlap each other
    ft = [(t, t.get_window_extent(r)) for t in fig.texts if t.get_visible() and t.get_text().strip()]
    ft += [(t, t.get_window_extent(r)) for t in tick_texts if t.get_visible() and t.get_text().strip()]      # notes must not touch axis labels either
    for i, (a, ba) in enumerate(ft):
        for b, bb in ft[i + 1:]:
            if ba.x0 < bb.x1 - 2 and bb.x0 < ba.x1 - 2 and ba.y0 < bb.y1 - 2 and bb.y0 < ba.y1 - 2:
                raise AssertionError(f"{name}: texts overlap: {a.get_text()[:30]!r} / {b.get_text()[:30]!r}")


def style_axes(ax):
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(AXIS); ax.spines["bottom"].set_linewidth(1.2)
    ax.grid(axis="y", color=GRID, lw=1.0); ax.grid(axis="x", visible=False); ax.set_axisbelow(True)
    ax.tick_params(axis="both", length=0, labelsize=13, pad=9)


def mark_break(ax, vx: float, text: str):
    """Dashed vertical marker with a label, e.g. where the source changes the definition of a series."""
    ax.axvline(vx, color=AXIS, lw=1.8, ls=(0, (5, 4)), zorder=1)
    ax.text(vx, ax.get_ylim()[1] * 0.985, text, ha="center", va="top", fontsize=12, color=MUTED, linespacing=1.3,
            bbox=dict(facecolor="white", edgecolor="none", pad=3.5), zorder=2)


def legend_row(fig, ax, handles, labels):
    fig.legend(handles, labels, loc="lower left", bbox_to_anchor=(M - 0.004, ax.get_position().y1 + 0.022), ncol=len(labels),
               frameon=False, fontsize=14 if len(labels) < 4 else 13.5, labelcolor=INK2, handlelength=2.0,
               columnspacing=2.6 if len(labels) < 4 else 1.7, handletextpad=0.7, borderaxespad=0)


# ------------------------------------------------------------------ line
@styled
def draw_line(spec: dict, out, colors: list[str] | None = None, note: str | None = None, labels_end: bool = True,
              styles: list[dict] | None = None, legend_order: list[int] | None = None, vline: tuple[float, str] | None = None):
    fig, y0 = frame(spec, note)
    top = y0 - 0.095                                                    # room for the legend row above the plot
    ax = fig.add_axes([0.135, 0.19, 0.835, top - 0.19])
    xs = spec["x"]["values"]
    full = list(range(min(xs), max(xs) + 1)); pos = {v: i for i, v in enumerate(xs)}          # break the line at years without data
    cols = colors or PAL
    series = spec["series"]
    ends = []
    for k, s in enumerate(series):
        raw = [np.nan if v is None else v for v in s["values"]]
        y = np.array([raw[pos[x]] if x in pos else np.nan for x in full], dtype=float)
        st = dict(lw=3.6, ms=7.2, z=3 + (len(series) - k)); st.update((styles or [{}] * len(series))[k])
        ax.plot(full, y, color=cols[k], lw=st["lw"], marker="o", ms=st["ms"], mfc=cols[k], mec="white", mew=1.6, solid_capstyle="round", zorder=st["z"])
        idx = np.where(~np.isnan(y))[0]
        if len(idx): ends.append((k, full[idx[-1]], y[idx[-1]]))
    ymax = np.nanmax([np.nanmax([np.nan if v is None else v for v in s["values"]]) for s in series])
    ax.set_ylim(0, ymax * 1.14)
    ax.set_xticks([x for x in full if x % 5 == 0]); ax.set_xlim(min(full) - 0.8, max(full) + 2.6)
    ax.yaxis.set_major_formatter(lambda v, _: num(v))
    ax.set_ylabel(series[0]["unit"], fontsize=13)
    ax.yaxis.set_label_coords((M + 0.008 - ax.get_position().x0) / ax.get_position().width, 0.5)
    style_axes(ax)
    if vline: mark_break(ax, *vline)
    if labels_end:                                                      # value labels at the right end; the higher one sits above, the lower below
        ordered = sorted(ends, key=lambda e: -e[2])
        for r, (k, x, v) in enumerate(ordered):
            above = r == 0 or len(ordered) == 1
            ax.annotate(num(v), (x, v), xytext=(11, 10 if above else -10), textcoords="offset points", fontsize=15, fontweight="bold",
                        color=cols[k], va="bottom" if above else "top", ha="left")
    if len(series) > 1:
        order = legend_order or list(range(len(series)))
        handles = [Line2D([0], [0], color=cols[k], lw=4, marker="o", ms=8, mfc=cols[k], mec="white") for k in order]
        legend_row(fig, ax, handles, [series[k]["name"] for k in order])
    check_bounds(fig, spec["id"])
    fig.savefig(out, dpi=DPI)
    plt.close(fig)


# ------------------------------------------------------------------ donut
@styled
def draw_donut(spec: dict, out, labels: list[str] | None = None, colors: list[str] | None = None, note: str | None = None,
               center_caption: str | None = None):
    fig, y0 = frame(spec, note)
    s = spec["series"][0]; vals = np.array(s["values"], dtype=float); tot = vals.sum()
    names = labels or spec["x"]["values"]
    cols = colors or [OTHER if str(n).lower().startswith("other") else PAL[i % len(PAL)] for i, n in enumerate(names)]
    top = y0 - 0.02
    side = min(top - 0.17, 0.62)
    ax = fig.add_axes([0.075, 0.17 + (top - 0.17 - side) / 2, side * H / W, side])
    ax.pie(vals, colors=cols, startangle=90, counterclock=False, wedgeprops=dict(width=0.32, edgecolor="white", linewidth=3.6))
    ax.set_aspect("equal")
    ax.text(0, 0.08, num(tot), ha="center", va="center", fontsize=40, fontweight="bold", color=INK)
    ax.text(0, -0.2, center_caption or f"{s['unit']} · {spec.get('year', '')}", ha="center", va="center", fontsize=14, color=MUTED)
    # label list: dot, name, share (bold) and value (grey), generously spaced
    n = len(vals); x_dot, x_name, x_val = 0.565, 0.595, 0.945
    area_top, area_bottom = top - 0.03, 0.2
    step = min(0.15, (area_top - area_bottom) / max(n, 1))
    y = (area_top + area_bottom) / 2 + step * (n - 1) / 2
    for i in range(n):
        fig.add_artist(Line2D([x_dot], [y], marker="o", ms=15, color=cols[i], transform=fig.transFigure, linestyle="none"))
        fit_text(fig, x_name, y - 0.006, names[i], x_val - 0.115 - x_name, fontsize=18, color=INK, va="bottom", ha="left", linespacing=1.12)   # long names wrap, never touch the %
        fig.text(x_name, y - 0.028, f"{num(vals[i])} {s['unit']}", fontsize=13.5, color=MUTED, va="center", ha="left")
        fig.text(x_val, y, f"{vals[i] / tot * 100:.1f}%", fontsize=24, color=INK, va="center", ha="right", fontweight="bold")
        y -= step
    check_bounds(fig, spec["id"])
    fig.savefig(out, dpi=DPI)
    plt.close(fig)


# ------------------------------------------------------------------ horizontal ranked bars
@styled
def draw_hbar(spec: dict, out, note: str | None = None, color: str | None = None, nd: int = 0):
    fig, y0 = frame(spec, note)
    s = spec["series"][0]
    pairs = sorted(zip(spec["x"]["values"], s["values"]), key=lambda p: p[1])               # smallest at the bottom, largest on top
    names, vals = [p[0] for p in pairs], np.array([p[1] for p in pairs], dtype=float)
    ax = fig.add_axes([0.255, 0.17, 0.69, (y0 - 0.02) - 0.17])
    col = color or PAL[0]
    ax.barh(range(len(vals)), vals, height=0.62, color=col, zorder=3)
    ax.set_yticks(range(len(vals))); ax.set_yticklabels(names)
    ax.set_xlim(0, vals.max() * 1.14); ax.set_ylim(-0.6, len(vals) - 0.4)
    ax.xaxis.set_major_formatter(lambda v, _: num(v))
    ax.text(1.0, 1.012, s["unit"], transform=ax.transAxes, ha="right", va="bottom", fontsize=13, color=MUTED)      # unit, top right (clear of the note)
    style_axes(ax)
    ax.grid(axis="y", visible=False); ax.grid(axis="x", color=GRID, lw=1.0)
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="y", labelsize=14, labelcolor=INK2, pad=12)
    for i, v in enumerate(vals):
        ax.text(v + vals.max() * 0.012, i, num(v, nd), va="center", ha="left", fontsize=14, fontweight="bold", color=INK, zorder=4)
    check_bounds(fig, spec["id"])
    fig.savefig(out, dpi=DPI)
    plt.close(fig)


# ------------------------------------------------------------------ grouped bars (categories on x, one bar per series)
@styled
def draw_grouped_bars(spec: dict, out, colors: list[str] | None = None, note: str | None = None, nd: int = 1, suffix: str = "%"):
    fig, y0 = frame(spec, note)
    top = y0 - 0.095
    ax = fig.add_axes([0.135, 0.19, 0.835, top - 0.19])
    cats = spec["x"]["values"]; series = spec["series"]; n = len(series)
    cols = colors or PAL
    group_w = 0.74; bw = group_w / n
    allv = np.array([[np.nan if v is None else v for v in s["values"]] for s in series], dtype=float)
    span = np.nanmax(allv) - min(0, np.nanmin(allv))
    for k, s in enumerate(series):
        xs = np.arange(len(cats)) + (k - (n - 1) / 2) * bw
        vals = allv[k]
        ax.bar(xs, vals, width=bw * 0.9, color=cols[k], zorder=3)
        for x, v in zip(xs, vals):
            if np.isnan(v): continue
            ax.annotate(f"{v:+.{nd}f}{suffix}" if v < 0 else f"{v:.{nd}f}{suffix}", (x, v), xytext=(0, 6 if v >= 0 else -6), textcoords="offset points",
                        ha="center", va="bottom" if v >= 0 else "top", fontsize=12.5, fontweight="bold", color=INK2, zorder=4)
    lo = min(0, np.nanmin(allv)); hi = np.nanmax(allv)
    ax.set_ylim(lo - span * 0.1 if lo < 0 else 0, hi + span * 0.14)
    ax.set_xticks(range(len(cats))); ax.set_xticklabels(cats)
    ax.set_xlim(-0.6, len(cats) - 0.4)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}{suffix}")
    ax.set_ylabel(series[0]["unit"], fontsize=13)
    ax.yaxis.set_label_coords((M + 0.008 - ax.get_position().x0) / ax.get_position().width, 0.5)
    style_axes(ax)
    ax.tick_params(axis="x", labelsize=15, labelcolor=INK, pad=12)
    ax.axhline(0, color=AXIS, lw=1.4, zorder=2)
    handles = [Line2D([0], [0], marker="s", ms=13, color=cols[k], linestyle="none") for k in range(n)]
    legend_row(fig, ax, handles, [s["name"] for s in series])
    check_bounds(fig, spec["id"])
    fig.savefig(out, dpi=DPI)
    plt.close(fig)


# ------------------------------------------------------------------ stacked bars on a true year axis (report gaps stay visible)
@styled
def draw_stacked_bars(spec: dict, out, colors: list[str], labels: list[str] | None = None, note: str | None = None,
                      vline: tuple[float, str] | None = None):
    fig, y0 = frame(spec, note)
    top = y0 - 0.095
    ax = fig.add_axes([0.135, 0.19, 0.835, top - 0.19])
    xs = np.array(spec["x"]["values"], dtype=float); series = spec["series"]
    names = labels or [s["name"] for s in series]
    data = np.array([[0 if v is None else v for v in s["values"]] for s in series], dtype=float)
    bottom = np.zeros(len(xs))
    for k in range(len(series)):
        ax.bar(xs, data[k], bottom=bottom, width=0.78, color=colors[k], edgecolor="white", linewidth=1.3, zorder=3)
        bottom += data[k]
    ax.set_ylim(0, bottom.max() * 1.2)
    ax.set_xlim(xs.min() - 1.3, xs.max() + 1.5)
    ax.set_xticks([x for x in range(int(xs.min()), int(xs.max()) + 1) if x % 5 == 0])
    ax.yaxis.set_major_formatter(lambda v, _: num(v))
    ax.set_ylabel(series[0]["unit"], fontsize=13)
    ax.yaxis.set_label_coords((M + 0.008 - ax.get_position().x0) / ax.get_position().width, 0.5)
    style_axes(ax)
    if vline: mark_break(ax, *vline)
    # total above the first bar and above the last bar of each run of consecutive report years
    runs = [i for i in range(len(xs)) if i == 0 or i == len(xs) - 1 or xs[i + 1] - xs[i] > 1]
    for i in runs:
        ax.annotate(num(bottom[i]), (xs[i], bottom[i]), xytext=(0, 8), textcoords="offset points", ha="center", va="bottom",
                    fontsize=12.5, fontweight="bold", color=INK2, zorder=4)
    handles = [Line2D([0], [0], marker="s", ms=13, color=colors[k], linestyle="none") for k in range(len(series))]
    legend_row(fig, ax, handles, names)
    check_bounds(fig, spec["id"])
    fig.savefig(out, dpi=DPI)
    plt.close(fig)
