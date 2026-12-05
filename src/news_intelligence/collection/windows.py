"""Split an anomaly window into calendar-month chunks so each search stays under
the per-query result caps (Google News ~100, Media Cloud page size)."""
from __future__ import annotations

from datetime import date

import pandas as pd


def month_chunks(start: date, end: date) -> list[tuple[date, date]]:
    """[start, end] -> consecutive (first_day, first_day_of_next_month) pieces,
    clipped to the window. End is exclusive, matching Google News `before:`."""
    s, e = pd.Timestamp(start), pd.Timestamp(end)
    out, cur = [], s
    while cur < e:
        nxt = min((cur + pd.offsets.MonthBegin(1)).normalize(), e)
        out.append((cur.date(), nxt.date()))
        cur = nxt
    return out
