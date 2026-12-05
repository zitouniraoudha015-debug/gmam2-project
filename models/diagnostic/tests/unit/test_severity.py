import numpy as np
import pandas as pd

from src.event_analysis.severity import months_in_tiers, severity_table, tier_for


def test_tiers():
    assert tier_for(1, 0.5) == "confirmed"
    assert tier_for(0, 3.0) == "strong" and tier_for(0, 2.5) == "moderate"
    assert tier_for(0, 1.9) == "weak" and tier_for(0, np.nan) == "weak"


def test_table_counts_detectors_and_selects_months():
    ep = pd.DataFrame([{"episode_id": "E1", "series": "consommation", "anomalous_months": "2020-05;2020-06",
                        "n_confirmed": 0, "max_abs_stl_z": 4.0, "best_priority": 2}])
    an = pd.DataFrame({"type_serie": ["consommation"] * 2, "month": pd.to_datetime(["2020-05-01", "2020-06-01"]),
                       "flagging_detectors": ["IF;STL", "IF;STL;Z"]})
    t = severity_table(ep, an)
    assert t.loc[0, "severity_tier"] == "strong" and t.loc[0, "m2_max_detectors_agree"] == 3
    ep2 = ep.merge(t, on="episode_id")
    assert months_in_tiers(ep2, ["strong"]) == {("consommation", pd.Timestamp("2020-05-01")), ("consommation", pd.Timestamp("2020-06-01"))}
    assert months_in_tiers(ep2, ["weak"]) == set()
