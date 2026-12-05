"""
Compliant fetch client.

Purpose: the single entry point every acquisition/scraper module should use
to retrieve remote content. Wires together RobotsChecker, DomainRateLimiter,
retry-with-backoff, response caching, and SnapshotWriter, returning a
FetchResult with an explicit status rather than raising on "soft" failures.

Status: INTERFACE + SKELETON ONLY. `fetch()` raises NotImplementedError.
No network request is made anywhere in this module.
"""
from __future__ import annotations

from dataclasses import dataclass

from .statuses import FetchStatus


@dataclass
class FetchResult:
    url: str
    status: FetchStatus
    content: bytes | None
    http_status_code: int | None
    content_sha256: str | None
    retrieved_at_utc: str | None
    error_message: str | None = None


class FetchClient:
    """Compliant fetch client (skeleton).

    Rules this client MUST enforce once implemented:
    - Check robots.txt via RobotsChecker before every request.
    - Enforce per-domain rate limiting via DomainRateLimiter.
    - Send a clear User-Agent (from TEI_USER_AGENT env var / config).
    - Retry transient failures with exponential backoff (see
      configs/pipeline.yaml retry_policy).
    - Cache responses to avoid redundant fetches within a run.
    - Save raw snapshots via SnapshotWriter with full provenance.
    - Never bypass paywalls, logins, or CAPTCHAs.
    - On any inaccessibility, return FetchStatus.UNAVAILABLE with metadata
      preserved — never fabricate content.
    """

    def __init__(self, user_agent: str, max_retries: int = 3, backoff_seconds: float = 2.0):
        self.user_agent = user_agent
        self.max_retries = max_retries
        self.backoff_seconds = backoff_seconds

    def fetch(self, url: str) -> FetchResult:
        raise NotImplementedError(
            f"FetchClient.fetch() is not implemented. Refusing to fetch "
            f"'{url}'. Implement robots.txt check, rate limiting, retry, "
            f"caching and snapshotting before enabling real network calls."
        )
