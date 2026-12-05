"""
Playwright fallback (documented last resort).

Purpose: only used when a local source genuinely requires JS rendering and
no other method (plain HTTP fetch, API, file download) works. Must still
respect robots.txt and terms of service — Playwright is not a bypass
mechanism for paywalls, logins or CAPTCHAs.

Status: NOT IMPLEMENTED. This module exists only to document the policy and
provide a stable import target for future local_sources parsers.
"""


class PlaywrightFallbackNotImplemented(Exception):
    """Raised whenever a caller attempts to use the Playwright fallback
    before it has been implemented and explicitly justified in
    docs/limitations.md for the specific source."""


def render_with_playwright(url: str) -> bytes:
    raise PlaywrightFallbackNotImplemented(
        f"Playwright fallback is not implemented and not justified for "
        f"'{url}'. Use FetchClient.fetch() first; only add a documented "
        f"Playwright-based parser if plain HTTP fetch is confirmed "
        f"insufficient for this specific source."
    )
