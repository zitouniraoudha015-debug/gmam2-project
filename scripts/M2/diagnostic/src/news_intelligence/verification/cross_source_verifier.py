"""
Cross-source verifier.

Purpose: compare an extracted event against independent sources
(additional articles, JORT text, ACLED records, Wayback snapshots) to
determine a verification_status. Must never set VERIFIED based solely on
LLM output or a single source.

Status: NOT IMPLEMENTED.
"""


def verify_event(event_record: dict, corroborating_sources: list[dict]) -> str:
    raise NotImplementedError("verify_event() is not implemented.")
