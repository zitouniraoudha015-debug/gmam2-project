"""
Fetch status enum.

Purpose: a single shared vocabulary for the outcome of any fetch attempt,
used consistently across every acquisition/scraper module.

Status: IMPLEMENTED (enum only; no logic).
"""
from enum import Enum


class FetchStatus(str, Enum):
    OK = "OK"
    UNAVAILABLE = "UNAVAILABLE"  # content not accessible (404, paywall, login, CAPTCHA)
    BLOCKED = "BLOCKED"  # disallowed by robots.txt or terms of service
    FAILED = "FAILED"  # transient/technical failure after retries exhausted
