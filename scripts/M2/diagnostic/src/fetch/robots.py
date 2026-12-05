"""
robots.txt checker.

Purpose: before any fetch, check the target domain's robots.txt and decide
whether the configured User-Agent is allowed to fetch the given path.

Inputs: a URL and a User-Agent string.
Outputs: bool (allowed/disallowed) plus the raw robots.txt fetch status.

Status: INTERFACE + SKELETON ONLY. `is_allowed()` raises NotImplementedError.
"""
from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlparse


@dataclass
class RobotsCheckResult:
    url: str
    user_agent: str
    allowed: bool | None  # None = could not be determined
    robots_txt_status: str  # mirrors configs/sources.yaml robots_txt_status values
    checked_at: str | None = None


class RobotsChecker:
    """Checks robots.txt compliance for a given domain + User-Agent.

    NOT IMPLEMENTED: no network request is made. Calling is_allowed() raises
    NotImplementedError so callers cannot silently assume permission.
    """

    def __init__(self, user_agent: str):
        self.user_agent = user_agent
        self._cache: dict[str, RobotsCheckResult] = {}

    def is_allowed(self, url: str) -> RobotsCheckResult:
        domain = urlparse(url).netloc
        raise NotImplementedError(
            f"RobotsChecker.is_allowed() is not implemented. "
            f"Refusing to assume permission for domain '{domain}'. "
            f"Implement via urllib.robotparser before enabling real fetches."
        )
