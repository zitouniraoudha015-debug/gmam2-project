"""
Unit tests for src/acquisition/economic/imf_sdmx.py and
src/news_intelligence/discovery/gdelt.py. All HTTP calls are mocked.
"""
import sys
from pathlib import Path
from unittest.mock import MagicMock

TEI_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TEI_ROOT.parent))

from TEI.src.acquisition.economic.imf_sdmx import fetch_imf  # noqa: E402
from TEI.src.news_intelligence.discovery.gdelt import discover_gdelt  # noqa: E402
from TEI.src.acquisition.result import AcquisitionStatus  # noqa: E402


def _mock_session(status_code=200, json_body=None, text="{}", url="http://example.com"):
    session = MagicMock()
    response = MagicMock()
    response.status_code = status_code
    response.json.return_value = json_body if json_body is not None else {}
    response.content = text.encode("utf-8")
    response.text = text
    response.url = url
    response.headers = {"Content-Type": "application/json"}
    session.get.return_value = response
    return session


def test_imf_success_parses_records():
    payload = {"values": {"NGDPD": {"TUN": {"2021": 45.0, "2022": 48.3}}}}
    session = _mock_session(json_body=payload)
    result = fetch_imf("gdp_current_usd", session=session)
    assert result.status == AcquisitionStatus.SUCCESS
    assert len(result.records) == 2
    assert result.records[0]["date"] == "2021"


def test_imf_no_data_returns_unavailable():
    payload = {"values": {"NGDPD": {}}}
    session = _mock_session(json_body=payload)
    result = fetch_imf("gdp_current_usd", session=session)
    assert result.status == AcquisitionStatus.UNAVAILABLE


def test_imf_http_error_returns_failed():
    session = _mock_session(status_code=503)
    result = fetch_imf("gdp_current_usd", session=session)
    assert result.status == AcquisitionStatus.FAILED


def test_gdelt_success_parses_articles():
    payload = {
        "articles": [
            {
                "url": "http://example.com/a",
                "title": "Tunisia energy news",
                "domain": "example.com",
                "language": "English",
                "seendate": "20230101120000",
                "tone": "-1.2",
            }
        ]
    }
    session = _mock_session(json_body=payload)
    result = discover_gdelt("Tunisia energy", session=session)
    assert result.status == AcquisitionStatus.SUCCESS
    assert len(result.records) == 1
    assert result.records[0]["domain"] == "example.com"


def test_gdelt_empty_results_is_success_not_failure():
    session = _mock_session(json_body={"articles": []})
    result = discover_gdelt("a very obscure query", session=session)
    assert result.status == AcquisitionStatus.SUCCESS
    assert result.records == []


def test_gdelt_invalid_json_returns_failed():
    session = MagicMock()
    response = MagicMock()
    response.status_code = 200
    response.json.side_effect = ValueError("not json")
    response.text = "query syntax error"
    response.content = b"query syntax error"
    response.url = "http://example.com"
    response.headers = {}
    session.get.return_value = response

    result = discover_gdelt("bad ((query", session=session)
    assert result.status == AcquisitionStatus.FAILED
    assert "syntax error" in result.error_message
