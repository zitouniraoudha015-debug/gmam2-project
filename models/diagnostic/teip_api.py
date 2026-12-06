"""Mount this router in TEIP and call run_m2_diagnostic from its M2 worker."""
import csv
import json
import subprocess
import sys
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

DIAGNOSTIC_ROOT = Path(__file__).resolve().parent
TEIP_ROOT = DIAGNOSTIC_ROOT.parents[1]
REPORTS_DIR = TEIP_ROOT / "data" / "models_output" / "m2" / "diagnostic" / "diagnostic_system_output"
router = APIRouter(prefix="/diagnostic", tags=["M2 diagnostic"])

def run_m2_diagnostic(python_executable: str | Path = sys.executable) -> None:
    subprocess.run(
        [str(python_executable), str(DIAGNOSTIC_ROOT / "scripts" / "run_diagnostic.py")],
        cwd=DIAGNOSTIC_ROOT,
        check=True,
    )


def read_latest() -> dict:
    try:
        return json.loads((REPORTS_DIR / "latest.json").read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise HTTPException(404, "No M2 diagnostic run has been published.") from exc


def resolve_artifact(manifest: dict, filename: str) -> Path:
    path = (REPORTS_DIR / manifest["artifacts"][filename]).resolve()
    if not path.is_relative_to(REPORTS_DIR.resolve()) or not path.is_file():
        raise HTTPException(404, "Diagnostic artifact unavailable.")
    return path


@router.get("/latest")
def latest() -> dict:
    manifest = read_latest()
    with resolve_artifact(manifest, "episodes.csv").open(encoding="utf-8", newline="") as episodes:
        return {**manifest, "episodes": list(csv.DictReader(episodes))}


@router.get("/report/{kind}")
def report(kind: str) -> FileResponse:
    names = {"dossier": "episode_influence_report.md", "summary": "anomaly_attribution_report.md"}
    if kind not in names:
        raise HTTPException(404, "Unknown diagnostic report.")
    return FileResponse(resolve_artifact(read_latest(), names[kind]), media_type="text/markdown")
