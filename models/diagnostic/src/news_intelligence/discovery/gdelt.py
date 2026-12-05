"""
GDELT discovery module (DOC 2.0 API).

Purpose: query GDELT for candidate news articles mentioning Tunisia/energy
topics (see configs/sources.yaml entry 'gdelt_doc'). This is a DISCOVERY
source only — it returns article metadata (title, url, domain, language,
tone, seendate), not verified events. Downstream NLP
(news_intelligence/extraction, verification) must process the discovered
articles before anything is treated as a structured event.

GKG (Global Knowledge Graph bulk files) is NOT implemented here — it
requires a separate selective-download strategy per the project spec and
is tracked as a pending item in IMPLEMENTATION_STATUS.md.

API docs: https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/
No authentication required.

Status: IMPLEMENTED (DOC 2.0 only). Makes real HTTP GET requests when
called.
"""
from __future__ import annotations

from typing import Any

import requests

from ...acquisition.result import AcquisitionResult, AcquisitionStatus
from ...fetch.rate_limiter import DomainRateLimiter
from ...fetch.snapshot import SnapshotWriter

BASE_URL = "https://api.gdeltproject.org/api/v2/doc/doc"


def discover_gdelt(
    query: str,
    max_records: int = 250,
    start_datetime: str | None = None,
    end_datetime: str | None = None,
    raw_snapshot_dir: str | None = None,
    session: requests.Session | None = None,
    limiter: DomainRateLimiter | None = None,
) -> AcquisitionResult:
    """Query GDELT DOC 2.0 for articles matching `query`.

    `query` follows GDELT's own query syntax, e.g.
    '"Tunisia" (energy OR electricity OR gas)'.
    `start_datetime`/`end_datetime` use GDELT's YYYYMMDDHHMMSS format.

    Returns one record per discovered article: {"url", "title", "domain",
    "language", "seendate", "tone", "source"}. Never fabricates an article;
    an empty result list with status SUCCESS means GDELT genuinely found
    nothing matching the query.
    """
    source_id = "gdelt_doc"
    params: dict[str, Any] = {
        "query": query,
        "mode": "artlist",
        "maxrecords": min(max_records, 250),  # GDELT DOC API hard cap
        "format": "json",
    }
    if start_datetime:
        params["startdatetime"] = start_datetime
    if end_datetime:
        params["enddatetime"] = end_datetime

    sess = session or requests
    if limiter is not None:
        limiter.acquire("api.gdeltproject.org")
    try:
        response = sess.get(BASE_URL, params=params, timeout=30)
    except requests.RequestException as exc:
        return AcquisitionResult.failed(source_id, f"Request error: {exc}")

    if response.status_code != 200:
        return AcquisitionResult.failed(
            source_id, f"HTTP {response.status_code}: {response.text[:300]}"
        )

    raw_snapshot_paths: list[str] = []
    if raw_snapshot_dir:
        try:
            meta = SnapshotWriter(raw_snapshot_dir).write(
                url=response.url,
                content=response.content,
                fetch_status="OK",
                content_type=response.headers.get("Content-Type"),
                http_status_code=response.status_code,
                file_extension=".json",
            )
            raw_snapshot_paths.append(str(meta.content_sha256))
        except FileExistsError:
            pass

    try:
        payload = response.json()
    except ValueError as exc:
        # GDELT returns plain-text error messages (not JSON) for malformed
        # queries — surface this clearly instead of a generic JSON error.
        return AcquisitionResult(
            source_id=source_id,
            status=AcquisitionStatus.FAILED,
            error_message=f"GDELT did not return valid JSON (likely a query "
            f"syntax error): {response.text[:300]}",
            raw_snapshot_paths=raw_snapshot_paths,
        )

    articles = payload.get("articles", [])
    records: list[dict[str, Any]] = [
        {
            "url": a.get("url"),
            "title": a.get("title"),
            "domain": a.get("domain"),
            "language": a.get("language"),
            "seendate": a.get("seendate"),
            "tone": a.get("tone"),
            "source": "gdelt_doc",
        }
        for a in articles
    ]

    return AcquisitionResult(
        source_id=source_id,
        status=AcquisitionStatus.SUCCESS,
        records=records,
        raw_snapshot_paths=raw_snapshot_paths,
    )
