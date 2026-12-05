import pandas as pd

from src.event_analysis.episode_report import tag_text
from src.event_analysis.policy_events import events_in_window, load_policy_events


def test_reference_file_loads_and_is_unverified_by_default():
    ev = load_policy_events()
    assert len(ev) >= 10 and set(ev.category) <= {"regime", "law_money", "law_energy"}
    assert not ev.verified.any()


def test_window_filter_inclusive():
    ev = pd.DataFrame({"date": pd.to_datetime(["2021-07-25", "2022-07-25"]), "category": "regime", "title": ["a", "b"]})
    assert [e["title"] for e in events_in_window(ev, "2021-05-01", "2021-07-31")] == ["a"]
    assert events_in_window(pd.DataFrame(columns=ev.columns), "2021-05-01", "2021-07-31") == []


def test_policy_tags_multilingual():
    assert "law_energy" in tag_text("Nouveau décret sur les tarifs de l'électricité de la STEG")
    assert "law_money" in tag_text("Loi de finances: accord avec le FMI sur la subvention")
    assert "regime_politics" in tag_text("Le président dissout le parlement")
    assert "law_money" in tag_text("صندوق النقد الدولي ودعم المحروقات")
