"""Per-domain rate limiter (monotonic clock, thread-safe).

Every acquisition adapter that talks to a throttled host should call
`limiter.acquire(domain)` before each request. `DEFAULT_INTERVALS` holds
conservative per-host minimum gaps; GDELT DOC 2.0 asks for ~1 request / 5 s.
"""
from __future__ import annotations

import threading
import time
from dataclasses import dataclass, field

DEFAULT_INTERVALS: dict[str, float] = {
    "api.gdeltproject.org": 6.0,
    "news.google.com": 3.0,
    "search.mediacloud.org": 1.5,
}


@dataclass
class DomainRateLimiter:
    min_interval_seconds: float = 1.0
    intervals: dict[str, float] = field(default_factory=lambda: dict(DEFAULT_INTERVALS))
    clock: object = time.monotonic
    sleep: object = time.sleep
    _last_request_at: dict[str, float] = field(default_factory=dict)
    _lock: threading.Lock = field(default_factory=threading.Lock)

    def interval_for(self, domain: str) -> float:
        return self.intervals.get(domain, self.min_interval_seconds)

    def acquire(self, domain: str) -> float:
        """Block until a request to `domain` is allowed. Returns seconds waited."""
        with self._lock:
            now = self.clock()
            last = self._last_request_at.get(domain)
            wait = 0.0 if last is None else max(0.0, last + self.interval_for(domain) - now)
            if wait > 0:
                self.sleep(wait)
            self._last_request_at[domain] = self.clock() if wait == 0 else now + wait
            return wait
