"""
Unit tests for event_schema.py (Pydantic validation) and
llm_event_extractor.py (OpenRouter call, mocked HTTP — no real LLM call in
the automated test suite; see scripts/ or manual smoke test for live
validation against the real configured model).
"""
import sys
from datetime import date
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from pydantic import ValidationError

TEI_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TEI_ROOT.parent))

from TEI.src.news_intelligence.extraction.event_schema import ExtractedEvent  # noqa: E402
from TEI.src.news_intelligence.extraction.llm_event_extractor import (  # noqa: E402
    extract_event_via_llm,
)

VALID_EVENT = {
    "event_id": "tun-2023-test",
    "title": "Test event",
    "description": "A test description.",
    "original_language": "en",
    "event_date": "2023-01-01",
    "publication_date": "2023-01-02",
    "collection_date": "2023-01-03",
    "event_category": "ENERGY_MARKET",
    "severity": 0.5,
    "evidence_confidence": 0.5,
    "verification_status": "UNVERIFIED",
}


def test_extracted_event_schema_accepts_valid_payload():
    event = ExtractedEvent.model_validate(VALID_EVENT)
    assert event.event_category == "ENERGY_MARKET"
    assert event.verification_status == "UNVERIFIED"


def test_extracted_event_schema_rejects_llm_self_verification():
    payload = dict(VALID_EVENT, verification_status="VERIFIED")
    with pytest.raises(ValidationError):
        ExtractedEvent.model_validate(payload)


def test_extracted_event_schema_rejects_invalid_category():
    payload = dict(VALID_EVENT, event_category="NOT_A_REAL_CATEGORY")
    with pytest.raises(ValidationError):
        ExtractedEvent.model_validate(payload)


def test_extracted_event_schema_rejects_out_of_range_severity():
    payload = dict(VALID_EVENT, severity=1.5)
    with pytest.raises(ValidationError):
        ExtractedEvent.model_validate(payload)


def test_extract_event_via_llm_no_provider_raises_not_implemented(monkeypatch):
    monkeypatch.delenv("TEI_LLM_PROVIDER", raising=False)
    with pytest.raises(NotImplementedError):
        extract_event_via_llm("some article text", provider=None)


def test_extract_event_via_llm_unsupported_provider_raises_not_implemented():
    with pytest.raises(NotImplementedError):
        extract_event_via_llm("text", provider="some_other_provider")


def test_extract_event_via_llm_missing_model_raises(monkeypatch):
    monkeypatch.delenv("TEI_LLM_MODEL", raising=False)
    with pytest.raises(NotImplementedError):
        extract_event_via_llm(
            "text", provider="openrouter", model=None, api_key="dummy"
        )


def test_extract_event_via_llm_missing_api_key_raises(monkeypatch):
    monkeypatch.delenv("TEI_LLM_API_KEY", raising=False)
    with pytest.raises(NotImplementedError):
        extract_event_via_llm(
            "text", provider="openrouter", model="qwen/qwen3", api_key=None
        )


def test_extract_event_via_llm_mocked_success():
    mock_response_json = {
        "choices": [
            {
                "message": {
                    "content": (
                        '{"title": "STEG maintenance", "description": "desc", '
                        '"original_language": "en", "event_category": '
                        '"INFRASTRUCTURE", "severity": 0.3, '
                        '"evidence_confidence": 0.6, '
                        '"verification_status": "UNVERIFIED"}'
                    )
                }
            }
        ]
    }

    with patch("TEI.src.news_intelligence.extraction.llm_event_extractor.requests") as mock_requests:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = mock_response_json
        mock_requests.post.return_value = mock_resp

        event = extract_event_via_llm(
            "STEG announced maintenance on a power line.",
            source_url="http://example.com/a",
            provider="openrouter",
            model="qwen/qwen3-235b-a22b",
            api_key="dummy_key",
        )

    assert isinstance(event, ExtractedEvent)
    assert event.event_category == "INFRASTRUCTURE"
    assert "http://example.com/a" in event.source_references


def test_extract_event_via_llm_invalid_json_raises_value_error():
    mock_response_json = {
        "choices": [{"message": {"content": "not valid json at all"}}]
    }
    with patch("TEI.src.news_intelligence.extraction.llm_event_extractor.requests") as mock_requests:
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = mock_response_json
        mock_requests.post.return_value = mock_resp

        with pytest.raises(ValueError):
            extract_event_via_llm(
                "text", provider="openrouter", model="qwen/qwen3-235b-a22b",
                api_key="dummy_key",
            )


def test_extract_event_via_llm_http_error_raises_runtime_error():
    with patch("TEI.src.news_intelligence.extraction.llm_event_extractor.requests") as mock_requests:
        mock_resp = MagicMock()
        mock_resp.status_code = 401
        mock_resp.text = "Unauthorized"
        mock_requests.post.return_value = mock_resp

        with pytest.raises(RuntimeError):
            extract_event_via_llm(
                "text", provider="openrouter", model="qwen/qwen3-235b-a22b",
                api_key="bad_key",
            )


def test_fallback_moves_to_next_model_on_402_only(monkeypatch):
    from src.news_intelligence.extraction import llm_event_extractor as m
    monkeypatch.setenv("TEI_LLM_FALLBACK_MODELS", "free/model-x")
    calls = []

    def fake(model, **kw):
        calls.append(model)
        if model == "paid/model":
            raise RuntimeError("OpenRouter request failed with HTTP 402: no credits")
        return "{}"
    monkeypatch.setattr(m, "_call_openrouter", fake)
    out, used = m._call_with_fallback(m._models_to_try("paid/model"), system_prompt="s", user_prompt="u",
                                      api_key="k", base_url="b")
    assert used == "free/model-x" and calls == ["paid/model", "free/model-x"]

    def bad(model, **kw): raise RuntimeError("HTTP 401: bad key")
    monkeypatch.setattr(m, "_call_openrouter", bad)
    import pytest
    with pytest.raises(RuntimeError, match="401"):
        m._call_with_fallback(["a", "b"], system_prompt="s", user_prompt="u", api_key="k", base_url="b")
