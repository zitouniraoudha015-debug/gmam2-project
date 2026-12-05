"""
Shared compliant fetch layer.

Purpose: provide a single, auditable HTTP fetch interface used by every
acquisition/scraper module, enforcing robots.txt compliance, per-domain rate
limiting, a clear User-Agent, retry with backoff, response caching, and raw
snapshot saving (URL + retrieval timestamp + content hash).

Status: INTERFACE + SKELETON ONLY. `fetch()` raises NotImplementedError.
No network request is made by this package yet.

Rules encoded here (see docs/limitations.md for full text):
- Respect robots.txt and terms of service.
- Never bypass paywalls, logins or CAPTCHAs.
- If content is inaccessible, keep metadata and mark status UNAVAILABLE.
- Never invent text.
- Playwright is a documented last resort only (see playwright_fallback.py).
"""
from .statuses import FetchStatus
from .client import FetchClient, FetchResult
from .robots import RobotsChecker
from .rate_limiter import DomainRateLimiter
from .snapshot import SnapshotWriter

__all__ = [
    "FetchStatus",
    "FetchClient",
    "FetchResult",
    "RobotsChecker",
    "DomainRateLimiter",
    "SnapshotWriter",
]
