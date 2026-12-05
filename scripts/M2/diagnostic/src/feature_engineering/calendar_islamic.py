"""Ramadan / Eid calendar features at monthly resolution (no external dependency).

Uses the arithmetical (tabular) Islamic calendar, which can differ from the
sighting-based dates used in Tunisia by about 1 to 2 days. That is fine for a
monthly share of days, but not for day-level work.
"""
from __future__ import annotations

import pandas as pd


def _gregorian_to_jdn(y: int, m: int, d: int) -> int:
    a = (14 - m) // 12
    yy, mm = y + 4800 - a, m + 12 * a - 3
    return d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045


def hijri_from_gregorian(y: int, m: int, d: int) -> tuple[int, int, int]:
    l = _gregorian_to_jdn(y, m, d) - 1948440 + 10632
    n = (l - 1) // 10631
    l = l - 10631 * n + 354
    j = ((10985 - l) // 5316) * ((50 * l) // 17719) + (l // 5670) * ((43 * l) // 15238)
    l = l - ((30 - j) // 15) * ((17719 * j) // 50) - (j // 16) * ((15238 * j) // 43) + 29
    hm = (24 * l) // 709
    hd = l - (709 * hm) // 24
    return 30 * n + j - 30, hm, hd


def monthly_religious_calendar(months: pd.DatetimeIndex) -> pd.DataFrame:
    """Share of each Gregorian month's days that fall in Ramadan, and in the Eid
    holidays (Eid al-Fitr: 1-3 Shawwal; Eid al-Adha: 10-13 Dhu al-Hijja)."""
    rows = []
    for m in months:
        days = pd.date_range(m, m + pd.offsets.MonthEnd(0), freq="D")
        ram = eid = 0
        for d in days:
            _, hm, hd = hijri_from_gregorian(d.year, d.month, d.day)
            ram += hm == 9
            eid += (hm == 10 and hd <= 3) or (hm == 12 and 10 <= hd <= 13)
        rows.append({"month": m, "ramadan_share": ram / len(days), "eid_share": eid / len(days)})
    out = pd.DataFrame(rows).set_index("month")
    out["ramadan_eid_share"] = out["ramadan_share"] + out["eid_share"]
    return out
