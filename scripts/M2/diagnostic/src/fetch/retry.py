"""Retry wrapper for acquisition adapters that return AcquisitionResult.
Retries only transient failures (timeouts, connection errors, 429, 5xx); permanent
errors (4xx other than 429, bad shape) are returned immediately."""
from __future__ import annotations

import time

_TRANSIENT = ("timed out", "timeout", "connection", "HTTP 429", "HTTP 500", "HTTP 502", "HTTP 503", "HTTP 504")


def retry_acquisition(fn, *args, attempts: int = 3, wait: float = 10.0, sleep=time.sleep, **kwargs):
    res = fn(*args, **kwargs)
    for i in range(1, attempts):
        msg = (res.error_message or "") if res.status.value == "FAILED" else ""
        if not any(t.lower() in msg.lower() for t in _TRANSIENT):
            break
        sleep(wait * i)
        res = fn(*args, **kwargs)
    return res
