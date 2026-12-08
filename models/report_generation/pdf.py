"""Render a branded PDF with dashboard-style charts and reproducible source notes."""
from datetime import datetime
from io import BytesIO
from pathlib import Path
from threading import Lock
from xml.sax.saxutils import escape

import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter, MaxNLocator
from PIL import Image as PillowImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Image, KeepTogether, LongTable, Paragraph, SimpleDocTemplate, Spacer, TableStyle

from .analysis import ROOT
from .schema import Chart, Report

DARK = "#003c36"
GREEN = "#087b65"
INK = "#17353d"
MUTED = "#536e78"
PALETTE = ("#056657", "#3288b3", "#bf782d", "#8758ba", "#c24b61", "#377b47")
CHART_RENDER = Lock()
WIDTH = A4[0] - 88


def chart_image(chart: Chart) -> Image:
    with CHART_RENDER:
        figure = Figure(figsize=(7.05, 2.85), dpi=175, layout="constrained")
        FigureCanvasAgg(figure)
        axes = figure.subplots()
        x = np.arange(len(chart.labels))
        if chart.band:
            lo, hi = (np.asarray(values, float) for values in chart.band)
            axes.fill_between(x, lo, hi, color="#a8e3d3", alpha=.64, label="95% interval")
        for index, series in enumerate(chart.series):
            y = np.asarray(series.values, float)
            color = PALETTE[index % len(PALETTE)]
            if chart.bars:
                axes.bar(x, y, color=color, width=.57, label=series.label)
            else:
                axes.plot(x, y, color=color, label=series.label, linewidth=1.75,
                          linestyle="--" if series.dashed else "-", marker="o" if len(x) <= 28 or np.isfinite(y).sum() == 1 else None,
                          markersize=3.4)
        ticks = sorted(set(np.linspace(0, len(x) - 1, min(len(x), 8), dtype=int).tolist()))
        axes.set_xticks(ticks, [chart.labels[i] for i in ticks], rotation=25 if len(chart.labels[0]) > 4 else 0)
        axes.set_ylabel(chart.unit, color=INK, fontsize=9)
        axes.yaxis.set_major_locator(MaxNLocator(nbins=5))
        axes.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:,.4f}".rstrip("0").rstrip(".")))
        axes.tick_params(colors=MUTED, labelsize=8, length=3)
        axes.set_axisbelow(True)
        axes.grid(axis="y", color="#e3eeea", linewidth=.7)
        for spine in ("top", "right"):
            axes.spines[spine].set_visible(False)
        for spine in ("bottom", "left"):
            axes.spines[spine].set_color("#c7d9d5")
        if not chart.bars:
            _, legend_labels = axes.get_legend_handles_labels()
            if len(legend_labels) > 1:
                axes.legend(loc="upper center", bbox_to_anchor=(.5, -.24), ncols=min(3, len(legend_labels)),
                            frameon=False, fontsize=8, labelcolor=INK)
        image = BytesIO()
        figure.savefig(image, format="png", facecolor="white")
        image.seek(0)
    return Image(image, width=WIDTH, height=WIDTH * 2.85 / 7.05)


def branded_logo() -> ImageReader | None:
    path = ROOT / "frontend/src/assets/wattan-logo.webp"
    if not path.is_file():
        return None
    with PillowImage.open(path) as logo:
        w, h = logo.size
        if w / h < 2.4:
            logo = logo.crop((int(w * .12), int(h * .265), int(w * .88), int(h * .594)))
        return ImageReader(logo.convert("RGB"))


def write_pdf(path: Path, report: Report, report_id: str, generated: datetime) -> None:
    body = ParagraphStyle("body", fontName="Helvetica", fontSize=9.7, leading=14,
                          textColor=colors.HexColor(INK), spaceAfter=9, splitLongWords=1)
    quiet = ParagraphStyle("quiet", parent=body, textColor=colors.HexColor(MUTED), fontSize=8.5, leading=13)
    title = ParagraphStyle("title", parent=body, fontName="Helvetica-Bold", fontSize=24, leading=29, spaceAfter=9)
    heading = ParagraphStyle("heading", parent=body, fontName="Helvetica-Bold", fontSize=13, leading=17,
                             spaceBefore=10, spaceAfter=6, keepWithNext=True)
    cell = ParagraphStyle("cell", parent=body, fontSize=8.3, leading=11, spaceAfter=0)
    table_header = ParagraphStyle("table header", parent=cell, textColor=colors.white, fontName="Helvetica-Bold")

    def para(value, style=body) -> Paragraph:
        return Paragraph(escape(str(value)), style)

    def format_number(value):
        if value is None:
            return "—"
        if isinstance(value, (float, np.floating)):
            if not np.isfinite(value):
                return "—"
            return f"{value:,.2f}" if abs(value) >= 1 or value == 0 else f"{value:.4g}"
        return value

    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=44, rightMargin=44, topMargin=96,
                            bottomMargin=48, title=report.title, author="WATTan")
    logo = branded_logo()

    def chrome(canvas, document):
        page_width, page_height = A4
        canvas.saveState()
        canvas.setFillColor(colors.HexColor(DARK))
        canvas.rect(0, page_height - 73, page_width, 73, fill=1, stroke=0)
        if logo:
            canvas.drawImage(logo, 44, page_height - 57, width=148, height=39, preserveAspectRatio=True, anchor="w")
        else:
            canvas.setFillColor(colors.white)
            canvas.setFont("Helvetica-Bold", 21)
            canvas.drawString(44, page_height - 44, "WATTan")
        canvas.setFont("Helvetica-Bold", 10)
        canvas.setFillColor(colors.white)
        canvas.drawRightString(page_width - 44, page_height - 40, report.category)
        canvas.setStrokeColor(colors.HexColor("#dceae6"))
        canvas.line(44, 37, page_width - 44, 37)
        canvas.setFillColor(colors.HexColor(MUTED))
        canvas.setFont("Helvetica", 8)
        canvas.drawString(44, 23, f"{report_id}  •  {generated:%Y-%m-%d} UTC")
        canvas.drawRightString(page_width - 44, 23, f"Page {document.page}")
        canvas.restoreState()

    story = [para(report.title, title), para(report.period, quiet)]
    if report.highlights:
        cells = [[para(value, heading) for _, value in report.highlights],
                 [para(label, quiet) for label, _ in report.highlights]]
        summary = LongTable(cells, colWidths=[WIDTH / len(cells[0])] * len(cells[0]))
        summary.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#eaf8f2")),
                                     ("TOPPADDING", (0, 0), (-1, 0), 9),
                                     ("BOTTOMPADDING", (0, -1), (-1, -1), 9)]))
        story.extend([KeepTogether([summary]), Spacer(1, 10)])

    for section in report.sections:
        story.append(para(section.title, heading))
        if section.text:
            story.append(para(section.text))
        if section.chart:
            story.extend([chart_image(section.chart), Spacer(1, 7)])
        if section.columns:
            rows = [[para(item, table_header) for item in section.columns]]
            rows.extend([[para(format_number(item), cell) for item in row] for row in section.rows])
            size = len(section.columns)
            widths = [WIDTH / size] * size
            if size == 5 and section.columns[0] == "Factor":
                widths = [WIDTH * part for part in (.29, .15, .18, .18, .20)]
            table = LongTable(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(GREEN)),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f8f5")]),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]))
            story.extend([table, Spacer(1, 7)])

    story.append(para("Sources and interpretation", heading))
    story.extend(para(source, quiet) for source in report.sources)
    story.extend(para(f"{name.upper()} · {value}", quiet) for name, value in report.model_runs.items())
    story.extend(para(note) for note in report.notes)
    doc.build(story, onFirstPage=chrome, onLaterPages=chrome)
