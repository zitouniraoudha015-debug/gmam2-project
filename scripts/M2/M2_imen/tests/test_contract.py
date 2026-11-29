"""Tests des sorties au format du contrat PDF (results/contract/). A lancer APRES src/export_contract.py.

Usage (depuis le dossier M2_imen/) :  python tests/test_contract.py     (ou pytest tests)
"""
from pathlib import Path
import json, re
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
C = ROOT / "results/contract"
META = ["run_id", "dataset_version", "model_version", "status"]
# colonnes minimales du PDF pour anomalies_tunisia.csv / diagnostic_alerts.csv (aucune ne doit manquer)
PDF_ANOM = ["month", "residual_gwh", "n_detectors", "severity", "anomaly_type", "run_id"]
PDF_ANOM_DESC = ["actual_gwh", "expected_gwh", "residual_pct"]
FILES = ["anomalies_tunisia.csv", "anomalies_tunisia_production.csv", "diagnostic_alerts.csv",
         "detection_performance.csv"]


def _r(name):
    return pd.read_csv(C / name, keep_default_na=False, na_values=[""])


def test_all_files_exist_and_carry_metadata():
    ids = set()
    for f in FILES:
        df = _r(f)
        assert len(df) > 0, f
        for c in META:
            assert c in df.columns and df[c].notna().all(), (f, c)
        assert set(df["status"]) <= {"SUCCEEDED", "PARTIAL", "FAILED"}, f
        ids |= set(df["run_id"])
    assert len(ids) == 1, ids
    m = json.loads((C / "run_metadata.json").read_text(encoding="utf-8"))
    assert ids == {m["run_id"]}


def test_anomalies_columns_and_types():
    for f in ("anomalies_tunisia.csv", "anomalies_tunisia_production.csv"):
        df = _r(f)
        for c in PDF_ANOM + PDF_ANOM_DESC:
            assert c in df.columns, (f, c)
        assert df["month"].astype(str).str.fullmatch(r"\d{4}-\d{2}").all()
        assert df["month"].is_unique and df["month"].is_monotonic_increasing       # un rang par mois, ordonne
        assert (df["actual_gwh"] > 0).all() and (df["expected_gwh"] > 0).all()       # aucune valeur manquante remplacee par 0
        assert np.allclose(df["residual_gwh"], df["actual_gwh"] - df["expected_gwh"], atol=2e-3)
        assert np.allclose(df["residual_pct"], 100 * df["residual_gwh"] / df["expected_gwh"], atol=2e-3)
        assert "z_robust" not in df.columns and "explained_share" not in df.columns
        assert "review_status" not in df.columns
        assert (df["status"] == "PARTIAL").all()


def test_alert_logic_is_consistent():
    for f in ("anomalies_tunisia.csv", "anomalies_tunisia_production.csv"):
        df = _r(f)
        al = df["alert_if"] == 1
        assert (df.loc[al, "severity"].isin(["medium", "high"])).all() and (df.loc[~al, "severity"] == "none").all()
        assert (df["n_detectors"] == df["alert_if"]).all()
        assert (df.loc[al, "anomaly_type"] == "unexplained").all()     # aucune explication confirmee dans ce module
        assert df.loc[al, "summary"].notna().all()
        assert (df.loc[al, "if_score"] > df.loc[al, "if_threshold"]).all() and (df.loc[~al, "if_score"] <= df.loc[~al, "if_threshold"]).all()
        assert (df.loc[df["alert_if_c02"] == 1, "alert_if"] == 1).all()   # c=2% est plus strict que c=5%


def test_alerts_evidence_and_diagnostic_are_linked():
    alerts = pd.concat([_r("anomalies_tunisia.csv"), _r("anomalies_tunisia_production.csv")])
    alerts = alerts[alerts["alert_if"] == 1]
    da = _r("diagnostic_alerts.csv")
    assert len(da) == len(alerts)
    assert (da["origin"] == "model_residual").all()
    # une alerte sur une donnee a provenance douteuse doit etre marquee « verifier la donnee d'abord »
    flagged = alerts[alerts["provenance_flag"] != "ok"]
    flagged_keys = flagged[["series", "month"]].drop_duplicates()
    flagged_da = da.merge(flagged_keys, on=["series", "month"], how="inner")
    assert (flagged_da["review_status"] == "TO_REVIEW_DATA_FIRST").all()


def test_scores_file_matches_contract_file():
    for key, f in (("consommation", "anomalies_tunisia.csv"), ("production", "anomalies_tunisia_production.csv")):
        sc = pd.read_csv(ROOT / f"results/csv/e1_v1_scores_{key}_A_commun.csv")
        df = _r(f)
        assert len(sc) == len(df)
        assert (sc["if_flag_c05"].values == df["alert_if"].values).all()
        assert (sc["date"].str[:7].values == df["month"].values).all()


def test_performance_table_is_sane():
    p = _r("detection_performance.csv")
    for c in ("precision", "recall", "f1", "false_alarm_rate"):
        assert p[c].between(0, 1).all(), c
    for (s, c, sg), g in p.groupby(["series", "c", "injected_sign"]):
        g = g.sort_values("magnitude_pct")
        assert g["recall"].iloc[-1] >= g["recall"].iloc[0], (s, c, sg)      # une anomalie plus grande est mieux detectee
    assert set(p["magnitude_pct"]) == {5, 10, 20}


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("OK ", name)
