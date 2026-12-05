"""
Unit tests for src/news_intelligence/discovery/media_cloud.py (mocked HTTP)
and src/acquisition/energy_markets/world_bank_pink_sheet.py (real XLSX
parsing against a small in-memory workbook built with openpyxl — no
network access, no real World Bank file download).
"""
import sys
from datetime import datetime
from io import BytesIO
from pathlib import Path
from unittest.mock import MagicMock

TEI_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TEI_ROOT.parent))

from TEI.src.news_intelligence.discovery.media_cloud import discover_media_cloud  # noqa: E402
from TEI.src.acquisition.energy_markets.world_bank_pink_sheet import (  # noqa: E402
    parse_pink_sheet_workbook,
)
from TEI.src.acquisition.result import AcquisitionStatus  # noqa: E402


def _mock_session(status_code=200, json_body=None, url="http://example.com"):
    session = MagicMock()
    response = MagicMock()
    response.status_code = status_code
    response.json.return_value = json_body if json_body is not None else {}
    response.content = b"{}"
    response.text = str(json_body)
    response.url = url
    response.headers = {"Content-Type": "application/json"}
    session.get.return_value = response
    return session


def test_media_cloud_missing_api_key_returns_unavailable(monkeypatch):
    monkeypatch.delenv("MEDIACLOUD_API_KEY", raising=False)
    result = discover_media_cloud(
        "Tunisia energy", "2023-01-01", "2023-02-01", api_key=None
    )
    assert result.status == AcquisitionStatus.UNAVAILABLE


def test_media_cloud_parses_stories():
    payload = {
        "stories": [
            {
                "id": 123,
                "title": "Tunisia gas supply",
                "url": "http://example.com/story",
                "media_name": "Example News",
                "language": "fr",
                "publish_date": "2023-01-15",
            }
        ]
    }
    session = _mock_session(json_body=payload)
    result = discover_media_cloud(
        "Tunisia energy", "2023-01-01", "2023-02-01", api_key="dummy", session=session
    )
    assert result.status == AcquisitionStatus.SUCCESS
    assert result.records[0]["story_id"] == 123


def _build_test_pink_sheet_bytes() -> bytes:
    """Builds a minimal real XLSX workbook mimicking the Pink Sheet
    structure, using openpyxl directly (genuine file format, no network)."""
    from openpyxl import Workbook

    wb = Workbook()
    sheet = wb.active
    sheet.title = "Monthly Prices"
    # A title/metadata block before the real header (mimics real Pink Sheet layout).
    sheet.append(["World Bank Commodity Price Data (Pink Sheet)"])
    sheet.append([])
    # Header row: first column is implicitly "date", rest are commodities.
    sheet.append(["", "Crude oil, average", "Crude oil, Brent", "Natural gas, US"])
    sheet.append([datetime(2023, 1, 1), 75.2, 78.1, 2.5])
    sheet.append([datetime(2023, 2, 1), 76.0, None, 2.6])

    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


def test_pink_sheet_parses_known_structure():
    content = _build_test_pink_sheet_bytes()
    result = parse_pink_sheet_workbook(content)
    assert result.status == AcquisitionStatus.SUCCESS
    commodities_found = {r["commodity"] for r in result.records}
    assert "crude_oil_average" in commodities_found
    assert "crude_oil_brent" in commodities_found
    jan_avg = next(
        r for r in result.records
        if r["commodity"] == "crude_oil_average" and r["date"] == "2023-01"
    )
    assert jan_avg["value"] == 75.2


def test_pink_sheet_preserves_null_values_without_imputation():
    content = _build_test_pink_sheet_bytes()
    result = parse_pink_sheet_workbook(content)
    feb_brent = next(
        r for r in result.records
        if r["commodity"] == "crude_oil_brent" and r["date"] == "2023-02"
    )
    assert feb_brent["value"] is None


def test_pink_sheet_missing_sheet_returns_unavailable():
    from openpyxl import Workbook

    wb = Workbook()
    buf = BytesIO()
    wb.save(buf)
    result = parse_pink_sheet_workbook(buf.getvalue(), sheet_name="Monthly Prices")
    assert result.status == AcquisitionStatus.UNAVAILABLE
