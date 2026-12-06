"""Google News RSS discovery (no API key).

Discovery only: returns headline metadata for candidate articles inside a date
window. Nothing here is a verified event. Google returns at most ~100 items per
query, so callers should query one anomaly window at a time.
"""
from __future__ import annotations

from calendar import timegm
from datetime import date, datetime, timezone
from typing import Any
from urllib.parse import quote_plus

import feedparser
import requests

from ...acquisition.result import AcquisitionResult, AcquisitionStatus
from ...fetch.rate_limiter import DomainRateLimiter

SOURCE_ID = "google_news_rss"
BASE_URL = "https://news.google.com/rss/search"
EDITIONS = {
    "fr": ("fr", "TN", "TN:fr"),
    "en": ("en", "TN", "TN:en"),
    "ar": ("ar", "TN", "TN:ar"),
}


def build_query(terms: str, start: date, end: date) -> str:
    """Google News supports after:/before: operators (YYYY-MM-DD, end exclusive)."""
    return f"{terms} after:{start.isoformat()} before:{end.isoformat()}"


def discover_google_news_rss(
    terms: str,
    start: date,
    end: date,
    language: str = "fr",
    session: requests.Session | None = None,
    limiter: DomainRateLimiter | None = None,
    max_records: int = 100,
) -> AcquisitionResult:
    if language not in EDITIONS:
        return AcquisitionResult.failed(SOURCE_ID, f"Unsupported language '{language}'")
    hl, gl, ceid = EDITIONS[language]
    url = f"{BASE_URL}?q={quote_plus(build_query(terms, start, end))}&hl={hl}&gl={gl}&ceid={ceid}"
    if limiter is not None:
        limiter.acquire("news.google.com")
    try:
        resp = (session or requests).get(
            url, timeout=30, headers=None if session is not None else {"User-Agent": "TEI-research/0.1"}
        )
    except requests.RequestException as exc:
        return AcquisitionResult.failed(SOURCE_ID, f"Request error: {exc}")
    if resp.status_code != 200:
        return AcquisitionResult.failed(SOURCE_ID, f"HTTP {resp.status_code}: {resp.text[:200]}")

    feed = feedparser.parse(resp.content)
    records: list[dict[str, Any]] = []
    for e in feed.entries[:max_records]:
        pub = None
        if getattr(e, "published_parsed", None):
            pub = datetime.fromtimestamp(timegm(e.published_parsed), tz=timezone.utc).isoformat()
        src = getattr(e, "source", None)
        records.append({
            "url": getattr(e, "link", None),
            "title": getattr(e, "title", None),
            "domain": (src.get("href") if src else None),
            "publisher": (src.get("title") if src else None),
            "language": language,
            "seendate": pub,
            "source": SOURCE_ID,
        })
    res = AcquisitionResult(source_id=SOURCE_ID, status=AcquisitionStatus.SUCCESS, records=records)
    if len(feed.entries) >= 100:
        res.warnings.append("Result cap (~100) reached; narrow the date window.")
    return res
