"""
LLM-based structured event extractor (provider-independent interface).

Purpose: given article text, extract a candidate structured event record
(category, dates, entities, lifecycle stage) using whichever LLM provider is
configured via TEI_LLM_PROVIDER/TEI_LLM_MODEL/TEI_LLM_BASE_URL/
TEI_LLM_API_KEY. When no provider is configured, this module must not be
invoked — pipeline falls back to NOT_IMPLEMENTED for this step, never to a
fabricated result.

Supported provider: "openrouter" (OpenAI-compatible chat completions API).
Project default model: Qwen3 (see .env.example TEI_LLM_MODEL).

IMPORTANT: LLM output is NEVER sufficient on its own to mark an event
VERIFIED (see configs/taxonomy.yaml verification_statuses and
docs/limitations.md) — enforced at the schema level in event_schema.py,
which rejects any extraction attempting to set verification_status to
VERIFIED.

The model is instructed to distinguish explicit source statements from its
own inference, and to leave fields empty/unknown rather than inventing
dates, actors, or impacts not present in the source text.

Status: IMPLEMENTED for the "openrouter" provider. Makes a real HTTP POST
to the configured LLM endpoint when called.
"""
from __future__ import annotations

import json
import os
import uuid
from datetime import date, datetime, timezone

import requests
from pydantic import ValidationError

from .event_schema import ExtractedEvent

SYSTEM_PROMPT = """You are a careful geopolitical and energy-sector event extraction assistant for Tunisia Energy Intelligence (TEI).

Given a news article (which may be in English, French, or Arabic), extract ONE structured event as strict JSON matching this schema:

{
  "event_id": "<a short slug you invent, e.g. tun-2023-01-steg-outage>",
  "title": "<concise event title>",
  "description": "<neutral factual summary, 1-3 sentences>",
  "original_language": "en|fr|ar",
  "event_date": "YYYY-MM-DD or null if not explicitly stated",
  "publication_date": "YYYY-MM-DD or null if not known",
  "collection_date": "YYYY-MM-DD (today's date, provided below)",
  "geography": ["list of place names mentioned"],
  "countries": ["ISO-ish country names mentioned"],
  "entities": ["organizations, companies, officials mentioned"],
  "event_category": "one of CLIMATE, ECONOMIC, POLITICAL, GEOPOLITICAL, ENERGY_MARKET, REGULATORY, INFRASTRUCTURE, INDUSTRIAL, SOCIAL, INTERNATIONAL_AGREEMENT, OTHER",
  "event_subcategory": "<free text, more specific than event_category, or null>",
  "energy_commodities": ["e.g. crude oil, natural gas, electricity"],
  "energy_infrastructure": ["e.g. pipeline, power plant name, port"],
  "affected_sectors": ["e.g. electricity generation, industrial"],
  "potential_mechanisms": ["plain-language causal hypotheses the TEXT supports, not your own speculation beyond the text"],
  "expected_direction": "positive|negative|mixed|unknown",
  "potential_energy_impact": ["short phrases"],
  "tunisia_relevance": "one of DIRECT_TUNISIA_IMPACT, REGIONAL_IMPACT, GLOBAL_INDIRECT_IMPACT, CONTEXTUAL_ONLY, UNKNOWN",
  "severity": 0.0 to 1.0,
  "evidence_confidence": 0.0 to 1.0,
  "estimated_persistence": "short-term|medium-term|long-term|permanent|unknown",
  "source_references": ["pass through the source_url given to you"],
  "evidence_passages": ["exact quoted passages from the article supporting your extraction"],
  "verification_status": "UNVERIFIED",
  "uncertainties": ["anything you are not confident about, or information the article does not state"]
}

CRITICAL RULES:
- verification_status MUST ALWAYS be "UNVERIFIED". You are not a verification system.
- Never invent a date, actor, or numeric impact not stated or clearly implied by the article text.
- If the article does not mention Tunisia at all, set tunisia_relevance to "GLOBAL_INDIRECT_IMPACT" or "CONTEXTUAL_ONLY" as appropriate, do not assume relevance.
- Output ONLY the JSON object, no other text, no markdown code fences.
"""


def _build_user_prompt(article_text: str, source_url: str | None, collection_date: date) -> str:
    return (
        f"collection_date: {collection_date.isoformat()}\n"
        f"source_url: {source_url or 'unknown'}\n\n"
        f"ARTICLE TEXT:\n{article_text}"
    )


def _call_openrouter(
    system_prompt: str,
    user_prompt: str,
    model: str,
    api_key: str,
    base_url: str,
    temperature: float = 0.1,
    timeout: int = 60,
    max_tokens: int = 800,
) -> str:
    url = base_url.rstrip("/") + "/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
        "response_format": {"type": "json_object"},
    }
    response = requests.post(url, headers=headers, json=body, timeout=timeout)
    if response.status_code != 200:
        raise RuntimeError(
            f"OpenRouter request failed with HTTP {response.status_code}: "
            f"{response.text[:500]}"
        )
    payload = response.json()
    try:
        return payload["choices"][0]["message"]["content"]
    except (KeyError, IndexError) as exc:
        raise RuntimeError(f"Unexpected OpenRouter response shape: {payload}") from exc


_FALLBACK_STATUS = ("HTTP 402", "HTTP 404", "HTTP 429", "HTTP 503")


def _models_to_try(primary: str) -> list[str]:
    """Primary model first, then TEI_LLM_FALLBACK_MODELS (comma separated, e.g. a
    free-tier model). Duplicates removed, order kept."""
    extra = [m.strip() for m in os.environ.get("TEI_LLM_FALLBACK_MODELS", "").split(",") if m.strip()]
    return list(dict.fromkeys([primary, *extra]))


def _call_with_fallback(models: list[str], **kw) -> tuple[str, str]:
    """Try each model; move on only for credit / availability / rate-limit errors.
    Returns (raw_output, model_used). Other errors are raised immediately."""
    errors = []
    for m in models:
        try:
            return _call_openrouter(model=m, **kw), m
        except RuntimeError as exc:
            if not any(code in str(exc) for code in _FALLBACK_STATUS):
                raise
            errors.append(f"{m}: {str(exc)[:120]}")
    raise RuntimeError("All configured LLM models failed: " + " | ".join(errors))


def extract_event_via_llm(
    article_text: str,
    source_url: str | None = None,
    provider: str | None = None,
    model: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
) -> ExtractedEvent:
    """Extract one structured event from `article_text` using the
    configured LLM provider.

    Reads TEI_LLM_PROVIDER / TEI_LLM_MODEL / TEI_LLM_API_KEY /
    TEI_LLM_BASE_URL from the environment unless overridden by arguments.

    Raises NotImplementedError if no provider is configured, or if the
    configured provider is not "openrouter" (the only implemented one).
    Raises ValueError if the LLM's output does not validate against
    ExtractedEvent (never silently coerces malformed output).
    """
    resolved_provider = provider or os.environ.get("TEI_LLM_PROVIDER", "").strip()
    if not resolved_provider:
        raise NotImplementedError(
            "No LLM provider configured (TEI_LLM_PROVIDER unset). "
            "extract_event_via_llm() cannot run, and non-LLM pipeline steps "
            "must continue independently of this function."
        )
    if resolved_provider != "openrouter":
        raise NotImplementedError(
            f"LLM provider '{resolved_provider}' is not implemented. Only "
            f"'openrouter' is currently supported."
        )

    resolved_model = model or os.environ.get("TEI_LLM_MODEL", "").strip()
    resolved_api_key = api_key or os.environ.get("TEI_LLM_API_KEY", "").strip()
    resolved_base_url = base_url or os.environ.get(
        "TEI_LLM_BASE_URL", "https://openrouter.ai/api/v1"
    ).strip()

    if not resolved_model:
        raise NotImplementedError("TEI_LLM_MODEL is not set; cannot call OpenRouter.")
    if not resolved_api_key:
        raise NotImplementedError("TEI_LLM_API_KEY is not set; cannot call OpenRouter.")

    collection_date = datetime.now(timezone.utc).date()
    user_prompt = _build_user_prompt(article_text, source_url, collection_date)

    raw_output, _model_used = _call_with_fallback(
        _models_to_try(resolved_model),
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
        api_key=resolved_api_key,
        base_url=resolved_base_url,
    )

    try:
        parsed = json.loads(raw_output)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"LLM did not return valid JSON: {raw_output[:500]}"
        ) from exc

    # Ensure required bookkeeping fields are present/consistent even if the
    # model omitted or mis-stated them.
    parsed.setdefault("event_id", f"tei-{uuid.uuid4().hex[:12]}")
    parsed["collection_date"] = collection_date.isoformat()
    if source_url:
        refs = parsed.get("source_references") or []
        if source_url not in refs:
            refs.append(source_url)
        parsed["source_references"] = refs

    try:
        return ExtractedEvent.model_validate(parsed)
    except ValidationError as exc:
        raise ValueError(
            f"LLM output failed schema validation: {exc}\nRaw output: {raw_output[:500]}"
        ) from exc
