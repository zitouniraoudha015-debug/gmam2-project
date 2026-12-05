from datetime import date

from src.news_intelligence.collection.windows import month_chunks


def test_chunks_cover_window_without_gaps_or_overlap():
    c = month_chunks(date(2013, 9, 1), date(2013, 12, 1))
    assert c == [(date(2013, 9, 1), date(2013, 10, 1)), (date(2013, 10, 1), date(2013, 11, 1)), (date(2013, 11, 1), date(2013, 12, 1))]


def test_partial_month_is_clipped():
    c = month_chunks(date(2020, 3, 15), date(2020, 4, 10))
    assert c == [(date(2020, 3, 15), date(2020, 4, 1)), (date(2020, 4, 1), date(2020, 4, 10))]
