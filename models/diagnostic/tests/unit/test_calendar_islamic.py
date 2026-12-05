from datetime import date, timedelta

import pandas as pd

from src.feature_engineering.calendar_islamic import hijri_from_gregorian, monthly_religious_calendar


def _first_ramadan(y):
    d = date(y, 1, 1)
    while hijri_from_gregorian(d.year, d.month, d.day)[1:] != (9, 1):
        d += timedelta(days=1)
    return d


def test_known_ramadan_starts_within_two_days():
    # Tunisia: 2020-04-24, 2023-03-23, 2024-03-11 (sighting-based; tabular may differ by 1-2 days)
    for y, actual in [(2020, date(2020, 4, 24)), (2023, date(2023, 3, 23)), (2024, date(2024, 3, 11))]:
        assert abs((_first_ramadan(y) - actual).days) <= 2


def test_monthly_shares():
    c = monthly_religious_calendar(pd.date_range("2023-01-01", "2023-06-01", freq="MS"))
    assert c.loc["2023-04-01", "ramadan_share"] > 0.6 and c.loc["2023-03-01", "ramadan_share"] > 0.2
    assert c.loc["2023-01-01", "ramadan_share"] == 0 and (c.ramadan_eid_share <= 1).all()
    assert c.loc["2023-06-01", "eid_share"] > 0   # Eid al-Adha ~ 28 Jun 2023 -> 2023-06
