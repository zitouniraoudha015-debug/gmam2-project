"""Local report generation and PDF export API."""
import logging
from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, status
from fastapi.responses import FileResponse

from models.report_generation import pipeline
from models.report_generation.schema import ReportRequest

logger = logging.getLogger(__name__)
PREFIX = "/api/v1/report-generation"
router = APIRouter(prefix=PREFIX, tags=["WATTan reports"])


@router.get("/options")
def options():
    return pipeline.catalog()


@router.post("/generate", status_code=status.HTTP_201_CREATED)
def generate(body: ReportRequest):
    try:
        result = pipeline.generate(body)
    except (FileNotFoundError, ImportError) as exc:
        raise HTTPException(503, str(exc)) from exc
    except (KeyError, ValueError) as exc:
        raise HTTPException(422, str(exc)) from exc
    except Exception as exc:
        logger.exception("Report generation failed")
        raise HTTPException(500, "Report generation failed. See the backend logs.") from exc
    base = f"{PREFIX}/{result['report_id']}/pdf"
    return {**result, "preview_url": base, "download_url": f"{base}?download=true"}


@router.get("/{report_id}/pdf")
def pdf(report_id: Annotated[str, Path(pattern=r"^WATTAN-[0-9]{8}T[0-9]{6}Z-[0-9a-f]{12}$")], download: bool = False):
    path = pipeline.pdf_path(report_id)
    if not path.is_file():
        raise HTTPException(404, "Report not found.")
    return FileResponse(path, media_type="application/pdf", filename=f"{report_id}.pdf",
                        content_disposition_type="attachment" if download else "inline")
