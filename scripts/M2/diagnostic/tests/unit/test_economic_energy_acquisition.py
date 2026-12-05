"""
Unit tests for economic/energy-market acquisition adapters
(world_bank, fred, eia). All HTTP calls are mocked — no real network
access occurs in this test module, per project testing policy (see
configs/testing.yaml: network.enabled=False).
"""
import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

TEI_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TEI_ROOT.parent))

from TEI.src.acquisition.economic.world_bank import fetch_world_bank  # noqa: E402
from TEI.src.acquisition.economic.fred import fetch_fred  # noqa: E402
from TEI.src.acquisition.energy_markets.eia import fetch_eia  # noqa: E402
from TEI.src.acquisition.result import AcquisitionStatus  # noqa: E402


def _mock_session(status_code=200, json_body=None, content=b"{}", url="http://example.com"):
    session = MagicMock()
    response = MagicMock()
    response.status_code = status_code
    response.json.return_value = json_body if json_body is not None else {}
    response.content = content
    response.text = str(json_body)
    response.url = url
    response.headers = {"Content-Type": "application/json"}
    session.get.return_value = response
    return session


def test_world_bank_success_parses_records():
    payload = [
        {"page": 1, "pages": 1, "total": 2},
        [
            {
                "indicator": {"value": "GDP (current US$)"},
                "country": {"value": "Tunisia"},
                "countryiso3code": "TUN",
                "date": "2022",
                "value": 123456.0,
            },
            {
                "indicator": {"value": "GDP (current US$)"},
                "country": {"value": "Tunisia"},
                "countryiso3code": "TUN",
                "date": "2021",
                "value": None,
            },
        ],
    ]
    session = _mock_session(json_body=payload)
    result = fetch_world_bank("gdp_current_usd", session=session)

    assert result.status == AcquisitionStatus.SUCCESS
    assert len(result.records) == 2
    assert result.records[0]["date"] == "2022"
    assert any(w for w in result.warnings)  # null-value warning present


def test_world_bank_handles_no_data():
    payload = [{"page": 1, "pages": 0, "total": 0}, None]
    session = _mock_session(json_body=payload)
    result = fetch_world_bank("gdp_current_usd", session=session)
    assert result.status == AcquisitionStatus.UNAVAILABLE


def test_world_bank_handles_http_error():
    session = _mock_session(status_code=500)
    result = fetch_world_bank("gdp_current_usd", session=session)
    assert result.status == AcquisitionStatus.FAILED
    assert result.error_message is not None


def test_fred_missing_api_key_returns_unavailable(monkeypatch):
    monkeypatch.delenv("FRED_API_KEY", raising=False)
    result = fetch_fred("DCOILWTICO", api_key=None)
    assert result.status == AcquisitionStatus.UNAVAILABLE
    assert "FRED_API_KEY" in result.warnings[0]


def test_fred_parses_observations_and_missing_dot_values():
    payload = {
        "observations": [
            {"date": "2022-01-01", "value": "95.5"},
            {"date": "2022-01-02", "value": "."},
        ]
    }
    session = _mock_session(json_body=payload)
    result = fetch_fred("DCOILWTICO", api_key="dummy_key", session=session)
    assert result.status == AcquisitionStatus.SUCCESS  # not all values null
    assert any("1/2" in w for w in result.warnings)
    assert result.records[0]["value"] == 95.5
    assert result.records[1]["value"] is None


def test_eia_missing_api_key_returns_unavailable(monkeypatch):
    monkeypatch.delenv("EIA_API_KEY", raising=False)
    result = fetch_eia("petroleum/pri/spt", api_key=None)
    assert result.status == AcquisitionStatus.UNAVAILABLE


def test_eia_parses_records():
    payload = {"response": {"data": [{"period": "2022-01", "value": 80.1}]}}
    session = _mock_session(json_body=payload)
    result = fetch_eia("petroleum/pri/spt", api_key="dummy_key", session=session)
    assert result.status == AcquisitionStatus.SUCCESS
    assert result.records[0]["period"] == "2022-01"
    assert result.records[0]["source"] == "eia_open_data"
