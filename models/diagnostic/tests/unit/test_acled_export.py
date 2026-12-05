import pandas as pd, pytest
from src.news_intelligence.discovery.acled_export import load_acled_export


def test_aggregated_weekly(tmp_path):
    p = tmp_path / "a.csv"
    pd.DataFrame({"WEEK": ["2023-01-02", "2023-01-09", "2023-03-06"],
                  "COUNTRY": ["Tunisia"] * 3, "EVENT_TYPE": ["Protests", "Riots", "Battles"],
                  "EVENTS": [5, 2, 1], "FATALITIES": [0, 0, 3]}).to_csv(p, index=False)
    m, w = load_acled_export(p)
    assert list(m["month"].dt.strftime("%Y-%m")) == ["2023-01", "2023-02", "2023-03"]
    assert m.loc[0, "events"] == 7 and m.loc[0, "protest_events"] == 5
    assert m.loc[1, "events"] == 0 and m.loc[2, "fatalities"] == 3
    assert any("aggregated" in x for x in w)


def test_event_level_and_country_filter(tmp_path):
    p = tmp_path / "e.csv"
    pd.DataFrame({"event_date": ["2022-05-01", "2022-05-20", "2022-05-21"],
                  "country": ["Tunisia", "Tunisia", "Libya"],
                  "event_type": ["Protests", "Protests", "Battles"],
                  "fatalities": [0, 1, 9]}).to_csv(p, index=False)
    m, w = load_acled_export(p)
    assert m.loc[0, "events"] == 2 and m.loc[0, "fatalities"] == 1


def test_missing_date_column_errors(tmp_path):
    p = tmp_path / "x.csv"; pd.DataFrame({"a": [1]}).to_csv(p, index=False)
    with pytest.raises(ValueError):
        load_acled_export(p)


def test_day_first_slash_dates_like_real_export(tmp_path):
    p = tmp_path / "d.csv"
    pd.DataFrame({"week": ["05/01/2013", "19/01/2013", "02/02/2013", "13/07/2013"],
                  "country": ["Tunisia"] * 4, "event_type": ["Protests"] * 4,
                  "events": [1, 2, 3, 4], "fatalities": [0] * 4}).to_csv(p, index=False)
    m, w = load_acled_export(p)
    assert not any("unparseable" in x for x in w)
    assert m.set_index("month")["events"].to_dict() == {
        pd.Timestamp("2013-01-01"): 3, pd.Timestamp("2013-02-01"): 3, pd.Timestamp("2013-03-01"): 0,
        pd.Timestamp("2013-04-01"): 0, pd.Timestamp("2013-05-01"): 0, pd.Timestamp("2013-06-01"): 0,
        pd.Timestamp("2013-07-01"): 4}