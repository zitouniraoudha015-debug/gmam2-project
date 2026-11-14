"""Export des sorties du Model 2 (Isolation Forest) au format du contrat de l'equipe (PDF « Structure finale »).

Entrees  : results/csv/residus_*.csv, e1_v1_scores_*_A_commun.csv, e1_v1_injection_scores_*.csv,
           data/processed/*_monthly_clean.csv, data/external/* (pour dataset_version)
Sorties  : results/contract/
    anomalies_tunisia.csv              consommation (serie du projet), un rang par mois EVALUE
    anomalies_tunisia_production.csv   production (serie secondaire, meme schema)
    diagnostic_alerts.csv              alertes seulement (vue pour l'interface)
    evidence.csv                       pieces justificatives = PROVENANCE des donnees (document, ligne du fichier)
    detection_performance.csv          precision / rappel / F1 / fausses alertes par amplitude d'anomalie injectee
    known_events_check.csv             le confinement de 2020 est-il detecte ? (test 8 du PDF)
    run_metadata.json                  run_id, versions, graines, statuts

Regles du contrat respectees : format long (une ligne par observation), unites explicites, une valeur manquante n'a
PAS de ligne et n'est jamais remplacee par 0 (une colonne non calculable est VIDE), chaque fichier porte run_id,
dataset_version, model_version et un statut. Contenu en anglais. Colonnes ajoutees : autorisees, aucune retiree.

STATUT : les fichiers d'anomalies sont PARTIAL car z_robust, explained_share et le type meteo/evenement ne
peuvent pas etre calcules dans ce module (pas de meteo, pas d'events_calendar, MAD = autre membre du groupe).

Usage (depuis le dossier M2_imen/) :  python src/export_contract.py
"""
from pathlib import Path
import hashlib, json, platform, sys
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import isolation_forest as ifo

ROOT = Path(__file__).resolve().parents[1]
CSV, PROC, OUT = ROOT / "results/csv", ROOT / "data/processed", ROOT / "results/contract"
RAW = [ROOT / "data/external/dataset_consommation_2005_03-2022_sources.xlsx", ROOT / "data/external/production_final_INS.csv"]

MODEL_VERSION = "m2-isolation-forest-v1.1.0"
DETECTOR = "isolation_forest_v1"
SERIES = {"consommation": ("consumption", "anomalies_tunisia.csv"),
          "production": ("production", "anomalies_tunisia_production.csv")}
RAW_PATH = {"consommation": "data/external/dataset_consommation_2005_03-2022_sources.xlsx",
            "production": "data/external/production_final_INS.csv"}
ALERT_C = "c05"                  # budget de marquage retenu pour l'alerte officielle (5 %)
STATUS_REASON = ("z_robust, explained_share and weather/event labels are not computed in this module "
                 "(no weather or events_calendar data; MAD detector owned by another team member)")
N_DRAWS, INJECT_FRACTION, DRAW_SEED = 1000, 0.20, 12345
EVENT_MONTHS = {"2020-03": "start of Covid-19 restrictions", "2020-04": "Covid-19 lockdown", "2020-05": "Covid-19 lockdown (easing)"}


def dataset_version() -> str:
    h = hashlib.sha256()
    for p in RAW:
        h.update(p.read_bytes())
    return h.hexdigest()[:12]


def meta(dv: str) -> dict:
    return {"run_id": f"m2if-{dv}-s{ifo.MAIN_SEED}", "dataset_version": dv, "model_version": MODEL_VERSION}


def with_meta(df: pd.DataFrame, m: dict, status: str, reason: str = "") -> pd.DataFrame:
    head = pd.DataFrame({**{k: [v] * len(df) for k, v in m.items()}, "status": [status] * len(df), "status_reason": [reason] * len(df)}, index=df.index)
    return pd.concat([head, df], axis=1)


def summary_sentence(r) -> str:
    if r["alert_if"] != 1:
        return ""
    sign = "above" if r["residual_gwh"] > 0 else "below"
    base = (f"{r['series']} {r['month']}: {r['actual_gwh']:.1f} GWh vs expected {r['expected_gwh']:.1f} GWh "
            f"({r['residual_pct']:+.1f}%, {sign} expectation); flagged by Isolation Forest (c=5%, "
            f"{100 * r['if_seed_freq']:.0f}% of seeds, severity {r['severity']}); cause not identified - to investigate.")
    if r["provenance_flag"] not in ("ok", ""):
        base += f" Data provenance flag: {r['provenance_flag']} - check the source first."
    return base


def build_series(key: str, m: dict) -> pd.DataFrame:
    name = SERIES[key][0]
    res = pd.read_csv(CSV / f"residus_{key}.csv", parse_dates=["date"], keep_default_na=False)
    for c in ("actual", "expected", "residual", "residual_pct"):
        res[c] = pd.to_numeric(res[c], errors="coerce")
    sc = pd.read_csv(CSV / f"e1_v1_scores_{key}_A_commun.csv", parse_dates=["date"])
    proc = pd.read_csv(PROC / f"{key}_monthly_clean.csv", parse_dates=["date"], keep_default_na=False)
    d = sc.merge(res[["date", "actual", "expected", "residual"]], on="date", how="left")
    d = d.merge(proc[["date", "source", "raw_row"]], on="date", how="left")
    out = pd.DataFrame({
        "series": name, "month": d["date"].dt.strftime("%Y-%m"), "unit": "GWh",
        "actual_gwh": d["actual"].round(3), "expected_gwh": d["expected"].round(3),
        "residual_gwh": d["residual"].round(3), "residual_pct": d["residual_pct"].round(3),
        "z_robust": np.nan,                                       # non calcule ici (MAD : autre membre) -> VIDE, jamais 0
        "if_score": d["if_score"], "if_threshold": d[f"if_tau_{ALERT_C}"],
        "alert_if": d[f"if_flag_{ALERT_C}"].astype(int), "alert_if_c02": d["if_flag_c02"].astype(int),
        "alert_if_c10": d["if_flag_c10"].astype(int), "if_seed_freq": d[f"if_freq_seeds_{ALERT_C}"],
        "n_train": d["n_train"]})
    out["n_detectors"] = out["alert_if"]            # nombre de detecteurs de CE module (1 max) ayant alerte ; le vote 2/3 se fait a l'integration
    out["severity"] = np.where(out["alert_if"] == 1, np.where(out["alert_if_c02"] == 1, "high", "medium"), "none")
    out["anomaly_type"] = np.where(out["alert_if"] == 1, "unexplained", "none")      # ni meteo ni evenements disponibles
    out["explained_share"] = np.nan
    out["main_factor"] = np.where(out["alert_if"] == 1, "none_identified", "")
    out["data_flag"], out["provenance_flag"] = d["data_flag"], d["provenance_flag"]
    out["review_status"] = np.where(out["alert_if"] != 1, "NOT_APPLICABLE",
                                    np.where(out["provenance_flag"] != "ok", "TO_REVIEW_DATA_FIRST", "TO_REVIEW"))
    out["evidence_id"] = np.where(out["alert_if"] == 1, "EV-" + name[:4].upper() + "-" + out["month"], "")
    out["summary"] = out.apply(summary_sentence, axis=1)
    out["_raw_row"], out["_source"] = d["raw_row"].values, d["source"].values
    out = out.sort_values("month").reset_index(drop=True)
    return out


def build_evidence(parts: dict, m: dict) -> pd.DataFrame:
    rows = []
    for key, df in parts.items():
        name = SERIES[key][0]
        for _, r in df[df["alert_if"] == 1].iterrows():
            rows.append({"evidence_id": r["evidence_id"], "series": name, "month": r["month"], "document": r["_source"],
                         "page": "", "raw_file": RAW_PATH[key], "raw_row": int(r["_raw_row"]),
                         "processed_file": f"data/processed/{key}_monthly_clean.csv",
                         "quality_flag": r["provenance_flag"],
                         "note": "page not documented in the raw file (to complete from the primary source)"})
    return pd.DataFrame(rows)


def performance(key: str) -> pd.DataFrame:
    """Precision / rappel / F1 / fausses alertes sur anomalies INJECTEES (walk-forward, modele et seuils du passe propre).
    Chaque tirage injecte une anomalie dans INJECT_FRACTION des mois evalues ; les autres restent reels. Un mois reel
    marque compte comme fausse alerte (conservateur : il peut s'agir d'une vraie anomalie)."""
    sc = pd.read_csv(CSV / f"e1_v1_scores_{key}_A_commun.csv", parse_dates=["date"])
    inj = pd.read_csv(CSV / f"e1_v1_injection_scores_{key}.csv", parse_dates=["date"])
    assert (sc["date"].values == inj["date"].values).all()
    n = len(sc); k = max(1, int(round(INJECT_FRACTION * n)))
    rng = np.random.default_rng(DRAW_SEED)
    idx = rng.random((N_DRAWS, n)).argsort(axis=1)[:, :k]
    mask = np.zeros((N_DRAWS, n), dtype=bool); np.put_along_axis(mask, idx, True, axis=1)
    rows = []
    for c in ifo.CS:
        cn = ifo.cname(c); tau = sc[f"if_tau_{cn}"].to_numpy(); clean = sc["if_score"].to_numpy() > tau
        for sg, mg in ifo.INJ:
            injected = inj[ifo.inj_name(sg, mg)].to_numpy() > tau
            flag = np.where(mask, injected[None, :], clean[None, :])
            tp = (mask & flag).sum(1); fp = (~mask & flag).sum(1); fn = k - tp; tn = (n - k) - fp
            prec = np.where(tp + fp > 0, tp / np.maximum(tp + fp, 1), np.nan)
            rec = tp / k; f1 = 2 * tp / (2 * tp + fp + fn); far = fp / (n - k)
            rows.append({"detector": DETECTOR, "series": SERIES[key][0], "c": c, "injected_sign": "+" if sg > 0 else "-",
                         "magnitude_pct": mg, "n_eval": n, "n_injected": k, "n_draws": N_DRAWS,
                         "precision": np.nanmean(prec), "precision_sd": np.nanstd(prec), "recall": rec.mean(), "recall_sd": rec.std(),
                         "f1": f1.mean(), "f1_sd": f1.std(), "false_alarm_rate": far.mean(), "false_alarm_rate_sd": far.std()})
    return pd.DataFrame(rows).round(3)


def known_events(m: dict) -> pd.DataFrame:
    rows = []
    for key in SERIES:
        res = pd.read_csv(CSV / f"residus_{key}.csv", parse_dates=["date"], keep_default_na=False)
        sc = pd.read_csv(CSV / f"e1_v1_scores_{key}_A_commun.csv", parse_dates=["date"]).set_index("date")
        res = res.set_index("date")
        for mo, ev in EVENT_MONTHS.items():
            t = pd.Timestamp(mo + "-01")
            ev_in = t in sc.index
            if ev_in:
                why, r = "", sc.loc[t]
                rows.append({"series": SERIES[key][0], "month": mo, "event": ev, "evaluated": True, "reason_not_evaluated": why,
                             "residual_pct": r["residual_pct"], "alert_if_c05": int(r["if_flag_c05"]), "if_seed_freq_c05": r["if_freq_seeds_c05"]})
            else:
                rr = res.loc[t]
                if rr["data_flag"] != "ok":
                    why = f"data_flag={rr['data_flag']} (value replaced or flagged suspect; not evaluated)"
                elif str(rr["reference_uses_flagged"]).lower() == "true":
                    why = "expected value uses a flagged month"
                else:
                    why = "excluded by the 3-month lag rule or the anti-leakage rule"
                rows.append({"series": SERIES[key][0], "month": mo, "event": ev, "evaluated": False, "reason_not_evaluated": why,
                             "residual_pct": np.nan, "alert_if_c05": np.nan, "if_seed_freq_c05": np.nan})
    return pd.DataFrame(rows)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    m = meta(dataset_version())
    parts = {k: build_series(k, m) for k in SERIES}
    for k, df in parts.items():
        pub = df.drop(columns=["_raw_row", "_source"])
        with_meta(pub, m, "PARTIAL", STATUS_REASON).to_csv(OUT / SERIES[k][1], index=False)
    alerts = pd.concat([df[df["alert_if"] == 1] for df in parts.values()])
    da = pd.DataFrame({"series": alerts["series"], "month": alerts["month"], "origin": "model_residual", "severity": alerts["severity"],
                       "review_status": alerts["review_status"], "evidence_id": alerts["evidence_id"], "detector": DETECTOR})
    with_meta(da.sort_values(["series", "month"]).reset_index(drop=True), m, "PARTIAL", STATUS_REASON).to_csv(OUT / "diagnostic_alerts.csv", index=False)
    with_meta(build_evidence(parts, m), m, "PARTIAL", "evidence = data provenance only; page numbers missing").to_csv(OUT / "evidence.csv", index=False)
    perf = pd.concat([performance(k) for k in SERIES])
    with_meta(perf, m, "SUCCEEDED").to_csv(OUT / "detection_performance.csv", index=False)
    with_meta(known_events(m), m, "SUCCEEDED").to_csv(OUT / "known_events_check.csv", index=False)
    import sklearn
    (OUT / "run_metadata.json").write_text(json.dumps({
        **m, "status": "PARTIAL", "status_reason": STATUS_REASON, "detector": DETECTOR, "alert_budget_c": 0.05,
        "main_seed": ifo.MAIN_SEED, "n_seeds_stability": ifo.N_SEEDS, "n_trees": ifo.N_TREES, "min_train": ifo.MIN_TRAIN,
        "injection": {"fraction": INJECT_FRACTION, "draws": N_DRAWS, "amplitudes_pct": [5, 10, 20], "signs": ["+", "-"]},
        "python": platform.python_version(), "pandas": pd.__version__, "numpy": np.__version__, "scikit_learn": sklearn.__version__}, indent=2) + "\n", encoding="utf-8")
    for k, df in parts.items():
        print(f"{SERIES[k][1]}: {len(df)} evaluated months, {int(df['alert_if'].sum())} alerts (c=5%)")
    print("Contract files written to", OUT)


if __name__ == "__main__":
    main()
