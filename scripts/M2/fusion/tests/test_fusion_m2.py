"""Tests de la fusion M2 : cas construits + test bout-en-bout sur mini-fichiers."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fusion_m2 as fm  # noqa: E402

N = None


def F(i, s, z):
    return fm.fuse_flags({"IF": i, "STL": s, "Z": z})


# ---- 1. Les 3 détecteurs disponibles -------------------------------------
def test_three_available_all_flag():
    r = F(1, 1, 1)
    assert r["final_status"] == "anomalie_confirmee" and r["priority_level"] == 1
    assert r["detectors_available"] == 3 and r["detectors_anomalous"] == 3
    assert r["final_score"] == 1.0 and r["evidence_coverage"] == "complete"
    assert not r["detectors_disagree"]


@pytest.mark.parametrize("flags", [(1, 1, 0), (1, 0, 1)])
def test_if_plus_one_residual_is_confirmed(flags):
    r = F(*flags)
    assert r["final_status"] == "anomalie_confirmee"
    assert r["detectors_disagree"] is True
    assert r["final_score"] == pytest.approx(2 / 3, abs=1e-3)


def test_residual_pair_if_silent_is_candidate_with_disagreement():
    r = F(0, 1, 1)
    assert r["final_status"] == "anomalie_candidate"
    assert r["candidate_type"] == "paire_STL_Z_IF_silencieux" and r["priority_level"] == 2
    assert r["if_disagrees"] is True


def test_if_alone_is_candidate_and_disagrees():
    r = F(1, 0, 0)
    assert r["final_status"] == "anomalie_candidate"
    assert r["candidate_type"] == "signal_unique_IF" and r["priority_level"] == 3
    assert r["if_disagrees"] is True


def test_three_available_no_signal():
    r = F(0, 0, 0)
    assert r["final_status"] == "aucune_anomalie_detectee"
    assert r["final_score"] == 0.0 and r["evidence_coverage"] == "complete"
    assert r["priority_level"] is None


# ---- 2. IF indisponible --------------------------------------------------
def test_if_missing_pair_flag_is_candidate_never_confirmed():
    r = F(N, 1, 1)
    assert r["final_status"] == "anomalie_candidate"
    assert r["candidate_type"] == "paire_STL_Z_IF_indispo"
    assert r["detectors_available"] == 2 and r["final_score"] == 1.0
    assert r["available_detectors"] == "STL;Z" and r["if_disagrees"] is False


def test_if_missing_is_not_counted_as_negative():
    # le dénominateur du score exclut IF : 1 signal sur 2 disponibles = 0.5 (pas 1/3)
    r = F(N, 1, 0)
    assert r["final_score"] == 0.5 and r["detectors_available"] == 2
    assert r["candidate_type"] == "signal_unique_STL"


def test_if_missing_no_signal():
    r = F(N, 0, 0)
    assert r["final_status"] == "aucune_anomalie_detectee"
    assert r["evidence_coverage"] == "partielle"


def test_never_confirmed_without_if():
    for s in (0, 1):
        for z in (0, 1):
            assert F(N, s, z)["final_status"] != "anomalie_confirmee"


# ---- 3. Un seul détecteur disponible --------------------------------------
@pytest.mark.parametrize("flags,ctype", [((N, 1, N), "signal_unique_STL"),
                                          ((N, N, 1), "signal_unique_Z"),
                                          ((1, N, N), "signal_unique_IF")])
def test_single_detector_with_signal_is_candidate(flags, ctype):
    r = F(*flags)
    assert r["final_status"] == "anomalie_candidate" and r["candidate_type"] == ctype
    assert r["evidence_coverage"] == "minimale" and r["final_score"] == 1.0


def test_single_detector_no_signal_low_coverage():
    r = F(N, 0, N)
    assert r["final_status"] == "aucune_anomalie_detectee"
    assert r["evidence_coverage"] == "minimale"


# ---- 4. Aucun détecteur disponible ----------------------------------------
def test_none_available_is_not_evaluable_not_normal():
    r = F(N, N, N)
    assert r["final_status"] == "non_evaluable"
    assert r["detectors_available"] == 0 and np.isnan(r["final_score"])
    assert r["evidence_coverage"] == "aucune"


def test_invalid_value_rejected():
    with pytest.raises(ValueError):
        fm.fuse_flags({"IF": 2, "STL": 0, "Z": 0})


def test_invariants_exhaustive():
    for i in (N, 0, 1):
        for s in (N, 0, 1):
            for z in (N, 0, 1):
                r = F(i, s, z)
                assert r["detectors_anomalous"] <= r["detectors_available"] <= 3
                assert (r["final_status"] == "non_evaluable") == (r["detectors_available"] == 0)
                if i != 1:
                    assert r["final_status"] != "anomalie_confirmee"
                if r["final_status"] == "aucune_anomalie_detectee":
                    assert r["detectors_anomalous"] == 0 and r["detectors_available"] >= 1
                if r["detectors_anomalous"] >= 1:
                    assert r["final_status"] in ("anomalie_confirmee", "anomalie_candidate")


# ---- 5. Bout-en-bout sur mini-fichiers (formats réels) ----------------------
@pytest.fixture()
def mini_root(tmp_path):
    root = tmp_path / "M2"
    (root / "M2_imen/results/contract").mkdir(parents=True)
    (root / "STL_decomposition/output/consumption").mkdir(parents=True)
    (root / "STL_decomposition/output/production").mkdir(parents=True)
    (root / "z_robust").mkdir(parents=True)
    months = ["2020-01", "2020-02", "2020-03", "2020-04", "2020-05", "2020-06"]
    # IF : 2020-03..2020-05 puis 2020-07 (trou en 2020-06) ; 2020-04 flag
    pd.DataFrame({"month": months[2:5] + ["2020-07"], "alert_if": [0, 1, 0, 0],
                  "if_score": [.5, .7, .4, .3], "if_threshold": [.6] * 4}
                 ).to_csv(root / "M2_imen/results/contract/anomalies_tunisia.csv", index=False)
    pd.DataFrame({"month": months[2:5], "alert_if": [0, 0, 0],
                  "if_score": [.5, .5, .4], "if_threshold": [.6] * 3}
                 ).to_csv(root / "M2_imen/results/contract/anomalies_tunisia_production.csv", index=False)
    # STL : 2020-01..2020-05 ; 2020-02 not_evaluated ; 2020-04 strong flag
    stl = pd.DataFrame({
        "month": months[:5],
        "alert_stl": [False, np.nan, False, True, False],
        "alert_level": ["none", "not_evaluated", "none", "strong", "none"],
        "z_robust": [0.1, np.nan, 0.2, 3.5, 0.0],
        "value_status": ["observed", "corrected_unverified", "observed", "observed",
                         "proxy_generation_equivalent"],
    })
    stl.to_csv(root / "STL_decomposition/output/consumption/detector_stl.csv", index=False)
    stl2 = stl.copy()
    stl2["alert_stl"] = [False] * 5
    stl2["alert_level"] = "none"
    stl2["value_status"] = "observed"
    stl2["z_robust"] = 0.0
    stl2.to_csv(root / "STL_decomposition/output/production/detector_stl.csv", index=False)
    # Z : 2020-02..2020-04 ; 2020-04 flag
    zz = pd.DataFrame({"Annee": [2020] * 3, "Mois": [2, 3, 4],
                       "Z_robuste": [0.3, 0.1, 4.0], "Anomalie": [False, False, True]})
    zz.to_excel(root / "z_robust/output_consumption_z_robust.xlsx", index=False)
    zz["Anomalie"] = False
    zz.to_excel(root / "z_robust/output_production_z_robust.xlsx", index=False)
    return root


def test_end_to_end_mini(mini_root, tmp_path):
    res = fm.run(mini_root, tmp_path / "out")
    c = res["consumption"].set_index("month")
    assert list(c.index) == ["2020-01", "2020-02", "2020-03", "2020-04", "2020-05",
                             "2020-06", "2020-07"]
    # 2020-04 : 3 détecteurs signalent -> confirmée
    assert c.at["2020-04", "final_status"] == "anomalie_confirmee"
    # 2020-02 : STL not_evaluated, IF absent, Z dispo sans signal -> n=1, aucune
    assert not c.at["2020-02", "stl_available"] and pd.isna(c.at["2020-02", "stl_anomaly"])
    assert c.at["2020-02", "detectors_available"] == 1
    assert c.at["2020-02", "final_status"] == "aucune_anomalie_detectee"
    assert c.at["2020-02", "evidence_coverage"] == "minimale"
    # 2020-01 : seul STL, sans signal
    assert c.at["2020-01", "detectors_available"] == 1
    # 2020-06 : aucun détecteur -> non évaluable (et pas normal)
    assert c.at["2020-06", "final_status"] == "non_evaluable"
    assert pd.isna(c.at["2020-06", "if_anomaly"]) and pd.isna(c.at["2020-06", "stl_anomaly"])
    # proxy warning + COVID
    assert "serie_proxy_STL" in c.at["2020-05", "warnings"]
    assert "fenetre_COVID" in c.at["2020-04", "warnings"]
    # le CSV ne contient aucun 0 pour un détecteur indisponible
    df = pd.read_csv(tmp_path / "out" / "anomalies_finales_consommation.csv")
    assert df.loc[df["if_available"] == False, "if_anomaly"].isna().all()  # noqa: E712
    assert (tmp_path / "out" / "run_info_fusion.json").exists()


def test_sources_not_modified(mini_root, tmp_path):
    files = [p for p in mini_root.rglob("*") if p.is_file()]
    before = {p: fm.sha256(p) for p in files}
    fm.run(mini_root, tmp_path / "out")
    assert before == {p: fm.sha256(p) for p in files}


def test_missing_source_raises(mini_root, tmp_path):
    (mini_root / "z_robust/output_production_z_robust.xlsx").unlink()
    with pytest.raises(FileNotFoundError):
        fm.run(mini_root, tmp_path / "out")


def test_duplicate_month_rejected(tmp_path):
    p = tmp_path / "a.csv"
    pd.DataFrame({"month": ["2020-01", "2020-01"], "alert_if": [0, 1],
                  "if_score": [.1, .2], "if_threshold": [.5, .5]}).to_csv(p, index=False)
    with pytest.raises(ValueError):
        fm.load_if(p)
