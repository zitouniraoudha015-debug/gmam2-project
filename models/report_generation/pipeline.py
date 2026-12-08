"""Report orchestration and atomic publication under the platform data folder."""
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
from uuid import uuid4

from .analysis import ROOT, comparison_catalog, comparison_report, forecast_catalog, forecast_report, historical_catalog, historical_report
from .pdf import write_pdf
from .schema import ReportRequest

OUTPUT = ROOT / "data/models_output/report_generation"


def catalog() -> dict:
    kinds = {"history": historical_catalog, "forecast": forecast_catalog, "comparison": comparison_catalog}
    options = {}
    for kind, load in kinds.items():
        try:
            options[kind] = {"available": True, **load()}
        except (ImportError, OSError, KeyError, ValueError) as exc:
            options[kind] = {"available": False, "message": str(exc)}
    return options


def generate(options: ReportRequest) -> dict:
    build = {"history": historical_report, "forecast": forecast_report, "comparison": comparison_report}[options.kind]
    report = build(options)
    now = datetime.now(timezone.utc)
    report_id = f"WATTAN-{now:%Y%m%dT%H%M%SZ}-{uuid4().hex[:12]}"
    OUTPUT.mkdir(parents=True, exist_ok=True)
    staged = OUTPUT / f".{report_id}.tmp"
    final = OUTPUT / report_id
    meta = {
        "report_id": report_id, "kind": options.kind, "title": report.title, "period": report.period,
        "generated_at": now.isoformat(), "parameters": options.model_dump(mode="json"),
        "sources": report.sources, "model_versions_and_runs": report.model_runs,
    }
    staged.mkdir()
    try:
        write_pdf(staged / "report.pdf", report, report_id, now)
        (staged / "manifest.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
        staged.rename(final)
    finally:
        if staged.exists():
            shutil.rmtree(staged)
    return meta


def pdf_path(report_id: str) -> Path:
    return OUTPUT / report_id / "report.pdf"
