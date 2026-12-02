"""Persistent ledger (JSON lines file) of LLM calls (token usage, latency, failures) and the daily call budget.

Recording never breaks the agent: storage errors are logged and ignored.
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from .. import store

logger = logging.getLogger("m4.llm.usage")


def _day_start() -> datetime:
    now = datetime.now(timezone.utc)
    return now.replace(hour=0, minute=0, second=0, microsecond=0)


LEDGER = "llm_calls.jsonl"
_FIELDS = ("purpose", "model_requested", "model_used", "status", "prompt_tokens", "completion_tokens",
           "reasoning_tokens", "total_tokens", "seconds", "error", "request_id")


def _since(days: int = 1) -> datetime:
    return _day_start() - timedelta(days=days - 1)


def _rows_since(since: datetime) -> list[dict]:
    return [r for r in store.read_lines(LEDGER) if (r.get("created_at") or "") >= since.isoformat()]


def record_call(entry: dict) -> None:
    try:
        store.append_line(LEDGER, {**{k: entry.get(k) for k in _FIELDS}, "created_at": store.now_iso()})
    except Exception as exc:  # pragma: no cover - ledger must never break the workflow
        logger.warning("LLM usage not recorded: %s", exc)


def calls_today() -> int:
    try:
        return len(_rows_since(_day_start()))
    except Exception:
        return 0


def usage_summary(days: int = 1) -> dict:
    """Calls and tokens since the start of the UTC day (days=1) or the last `days` days."""
    since = _since(days)
    try:
        rows = sorted(_rows_since(since), key=lambda r: r.get("created_at") or "", reverse=True)
    except Exception:
        rows = []
    ok = [r for r in rows if r.get("status") == "ok"]
    by_purpose: dict[str, int] = {}
    for r in rows:
        by_purpose[r.get("purpose") or "?"] = by_purpose.get(r.get("purpose") or "?", 0) + 1
    return {"since": since.isoformat(), "calls": len(rows), "successful": len(ok),
            "failed": len(rows) - len(ok), "total_tokens": sum(r.get("total_tokens") or 0 for r in ok),
            "prompt_tokens": sum(r.get("prompt_tokens") or 0 for r in ok),
            "completion_tokens": sum(r.get("completion_tokens") or 0 for r in ok),
            "by_purpose": by_purpose, "models": sorted({r["model_used"] for r in ok if r.get("model_used")}),
            "last_error": next((r.get("error") for r in rows if r.get("status") != "ok"), None)}
