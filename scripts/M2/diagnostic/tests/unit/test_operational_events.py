import json
import pandas as pd
import pytest
from src.event_analysis.operational_events import (build_worksheet, load_operational_events, operational_in_window,
                                                   worksheet_to_events)


def _write(tmp_path, rows):
    p = tmp_path / "ops.csv"
    pd.DataFrame(rows).to_csv(p, index=False); return p


ROW = dict(date_start="2019-08-10", date_end="2019-08-12", category="plant_outage", series_affected="production",
           title="Unit trip", detail="", source_name="STEG", source_url="https://steg.example/x", verified="true")


def test_load_validates_and_verified_requires_url(tmp_path):
    p = _write(tmp_path, [ROW, {**ROW, "title": "B", "source_url": "", "date_start": "2019-09-01", "date_end": ""}])
    df = load_operational_events(p)
    assert df.verified.tolist() == [True, False]                  # no URL -> never verified
    assert df.loc[1, "date_end"] == df.loc[1, "date_start"]       # missing end defaults to start
    with pytest.raises(ValueError):
        load_operational_events(_write(tmp_path, [{**ROW, "category": "made_up"}]))


def test_missing_file_is_empty(tmp_path):
    assert load_operational_events(tmp_path / "nope.csv").empty


def test_window_overlap_and_series_filter(tmp_path):
    df = load_operational_events(_write(tmp_path, [ROW, {**ROW, "title": "C", "series_affected": "both", "date_start": "2020-01-01", "date_end": "2020-01-02"}]))
    assert [e["title"] for e in operational_in_window(df, "2019-08-12", "2019-08-31", "production")] == ["Unit trip"]   # overlaps on one day
    assert operational_in_window(df, "2019-08-01", "2019-08-31", "consommation") == []                                   # wrong series
    assert [e["title"] for e in operational_in_window(df, "2020-01-01", "2020-01-31", "consommation")] == ["C"]        # 'both'


def test_worksheet_and_import(tmp_path):
    art = tmp_path / "a.jsonl"
    arts = [{"title": "Coupure de courant généralisée à Tunis", "url": "http://x/1", "publisher": "P", "published": "2019-07-20"},
            {"title": "Coupure de courant généralisée à Tunis", "url": "http://x/2", "publisher": "Q", "published": "2019-07-21"},   # duplicate title
            {"title": "Match de football", "url": "http://x/3", "publisher": "P", "published": "2019-07-22"},                          # not operational
            {"title": "Coupure de courant", "url": "http://x/4", "publisher": "P", "published": "2018-01-01"}]                         # outside window
    art.write_text("\n".join(json.dumps(a) for a in arts), encoding="utf-8")
    eps = pd.DataFrame({"episode_id": ["CONS-2019-07"], "start": [pd.Timestamp("2019-07-01")],
                        "window_start": [pd.Timestamp("2019-05-01")], "window_end": [pd.Timestamp("2019-07-01")]}).set_index("episode_id", drop=False)
    evid = pd.DataFrame({"episode_id": ["CONS-2019-07"], "series": ["consommation"], "direction": ["below_expected"], "severity_tier": ["strong"]})
    ws = build_worksheet(eps, evid, art)
    assert (ws.kind == "news_candidate").sum() == 1 and (ws.kind == "manual_search").sum() == 1
    ws.loc[ws.kind == "news_candidate", ["keep_y_n", "category"]] = ["y", "grid_incident"]
    ev = worksheet_to_events(ws)
    assert len(ev) == 1 and ev.loc[0, "verified"] == "false" and ev.loc[0, "series_affected"] == "consommation"
    ws.loc[ws.kind == "news_candidate", "official_source_url"] = "https://steg.example/communique"
    assert worksheet_to_events(ws).loc[0, "verified"] == "true"
