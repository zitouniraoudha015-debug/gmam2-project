"""
Media Cloud discovery module.

Purpose: query Media Cloud for candidate articles mentioning Tunisia/energy
topics (see configs/sources.yaml entry 'media_cloud'). Requires
MEDIACLOUD_API_KEY. This is a DISCOVERY source only, like GDELT — returned
articles are candidates for downstream NLP extraction/verification, not
verified events.

API docs: https://search.mediacloud.org/api-landing (Search API v2)

Status: IMPLEMENTED. Makes real HTTP GET requests when called.
"""
from __future__ import annotations

import os
from typing import Any

import requests

from ...acquisition.result import AcquisitionResult, AcquisitionStatus
from ...fetch.snapshot import SnapshotWriter

BASE_URL = "https://search.mediacloud.org/api/search/story-list/"


def discover_media_cloud(
    query: str,
    start_date: str,
    end_date: str,
    collection_ids: list[int] | None = None,
    api_key: str | None = None,
    raw_snapshot_dir: str | None = None,
    session: requests.Session | None = None,
) -> AcquisitionResult:
    """Query Media Cloud's Search API for stories matching `query` within
    [start_date, end_date] (YYYY-MM-DD). `collection_ids` optionally scopes
    the search to specific Media Cloud collections (e.g. a regional/
    Tunisia-relevant collection); left unset searches the default scope.

    Returns UNAVAILABLE (not FAILED) if MEDIACLOUD_API_KEY is missing.
    Returns one record per discovered story: {"story_id", "title", "url",
    "media_name", "language", "publish_date", "source"}.
    """
    source_id = "media_cloud"
    key = api_key or os.environ.get("MEDIACLOUD_API_KEY", "").strip()
    if not key:
        return AcquisitionResult.unavailable(
            source_id, "MEDIACLOUD_API_KEY is not set in the environment."
        )

    params: dict[str, Any] = {
        "q": query,
        "start_date": start_date,
        "end_date": end_date,
        "key": key,
    }
    if collection_ids:
        params["collections"] = ",".join(str(c) for c in collection_ids)

    sess = session or requests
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
        return AcquisitionResult.failed(source_id, f"Invalid JSON response: {exc}")

    stories = payload.get("stories", payload if isinstance(payload, list) else [])
    records: list[dict[str, Any]] = [
        {
            "story_id": s.get("id") or s.get("stories_id"),
            "title": s.get("title"),
            "url": s.get("url"),
            "media_name": s.get("media_name"),
            "language": s.get("language"),
            "publish_date": s.get("publish_date"),
            "source": "media_cloud",
        }
        for s in stories
    ]

    return AcquisitionResult(
        source_id=source_id,
        status=AcquisitionStatus.SUCCESS,
        records=records,
        raw_snapshot_paths=raw_snapshot_paths,
    )
