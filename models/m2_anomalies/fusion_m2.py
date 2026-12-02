#!/usr/bin/env python3
"""Fusion des trois détecteurs M2 (Isolation Forest, STL, Z-score robuste).

Lit les résultats EXISTANTS des trois détecteurs (aucun recalcul, aucune
modification des fichiers sources) et produit une décision finale par mois,
séparément pour la consommation et la production.

Règle de décision (voir 02_strategie_fusion.md, validée par l'équipe)
---------------------------------------------------------------------
Chaque détecteur vaut 1 (signale), 0 (ne signale pas) ou None (indisponible).
Une valeur indisponible n'est JAMAIS convertie en 0.
n = nb de détecteurs disponibles, k = nb de détecteurs qui signalent.

    n == 0                              -> non_evaluable
    IF == 1 et k >= 2                   -> anomalie_confirmee
    k >= 1 (sinon)                      -> anomalie_candidate
    k == 0                              -> aucune_anomalie_detectee

« anomalie_confirmee » = accord statistique de deux familles de détecteurs
(IF + au moins un détecteur de résidu), pas une preuve d'anomalie réelle.
STL et Z appartiennent à la même famille (résidu robuste / MAD).

Usage
-----
    python fusion_m2.py [--m2-root CHEMIN_VERS_M2] [--out-dir CHEMIN_SORTIE]

Par défaut, --m2-root est le dossier parent de ``fusion/`` (le dossier M2) et
--out-dir est ``fusion/output``.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Optional

import numpy as np
import pandas as pd

FUSION_VERSION = "1.0.0"

# Poids du score descriptif (final_score). Égaux : voir 02_strategie_fusion.md §3.
# Le statut n'utilise PAS ces poids (règle structurelle par familles).
WEIGHTS = {"IF": 1 / 3, "STL": 1 / 3, "Z": 1 / 3}
DETECTORS = ("IF", "STL", "Z")
DISPLAY = {"IF": "IF", "STL": "STL", "Z": "Z robuste"}

COVID_WINDOW = ("2020-03", "2020-06")  # fenêtre documentée dans la doc STL

# Chemins relatifs à --m2-root (conventions du dossier M2 de la branche main_1)
SERIES = {
    "consumption": {
        "label": "consommation",
        "if_csv": "M2_imen/results/contract/anomalies_tunisia.csv",
        "stl_csv": "STL_decomposition/output/consumption/detector_stl.csv",
        "z_xlsx": "z_robust/output_consumption_z_robust.xlsx",
        "out": "anomalies_finales_consommation.csv",
    },
    "production": {
        "label": "production",
        "if_csv": "M2_imen/results/contract/anomalies_tunisia_production.csv",
        "stl_csv": "STL_decomposition/output/production/detector_stl.csv",
        "z_xlsx": "z_robust/output_production_z_robust.xlsx",
        "out": "anomalies_finales_production.csv",
    },
}

FINAL_COLUMNS = [
    "date", "month", "type_serie",
    "if_available", "if_anomaly",
    "stl_available", "stl_anomaly",
    "z_robust_available", "z_robust_anomaly",
    "detectors_available", "detectors_anomalous",
    "final_score", "final_status",
    "contributing_methods", "explanation",
    "candidate_type", "priority_level", "evidence_coverage",
    "available_detectors", "flagging_detectors", "unavailable_detectors",
    "unavailable_reasons", "detectors_disagree", "if_disagrees",
    "if_score", "if_threshold", "if_margin",
    "stl_z", "stl_alert_level", "z_robust_value", "warnings",
]


# --------------------------------------------------------------------------
# Cœur de la règle (fonction pure, testable)
# --------------------------------------------------------------------------
def fuse_flags(flags: Dict[str, Optional[int]]) -> dict:
    """Applique la règle de fusion à un mois.

    ``flags`` : {'IF': 1|0|None, 'STL': ..., 'Z': ...} ; None = indisponible.
    """
    for name in DETECTORS:
        v = flags.get(name)
        if v not in (None, 0, 1):
            raise ValueError(f"Valeur invalide pour {name}: {v!r} (attendu 0, 1 ou None)")
    avail = [d for d in DETECTORS if flags.get(d) is not None]
    flagged = [d for d in avail if flags[d] == 1]
    n, k = len(avail), len(flagged)

    if n == 0:
        status, ctype, prio = "non_evaluable", "", None
    elif flags.get("IF") == 1 and k >= 2:
        status, ctype, prio = "anomalie_confirmee", "", 1
    elif k >= 1:
        status, prio = "anomalie_candidate", None
        if flags.get("STL") == 1 and flags.get("Z") == 1:
            ctype = ("paire_STL_Z_IF_indispo" if flags.get("IF") is None
                     else "paire_STL_Z_IF_silencieux")
            prio = 2
        else:
            ctype = f"signal_unique_{flagged[0]}"
            prio = 3
    else:
        status, ctype, prio = "aucune_anomalie_detectee", "", None

    wsum = sum(WEIGHTS[d] for d in avail)
    score = (sum(WEIGHTS[d] for d in flagged) / wsum) if n else np.nan

    stl, z, i = flags.get("STL"), flags.get("Z"), flags.get("IF")
    if_disagrees = bool(i is not None and stl is not None and z is not None
                        and stl == z and i != stl)
    return {
        "detectors_available": n,
        "detectors_anomalous": k,
        "final_score": round(float(score), 4) if n else np.nan,
        "final_status": status,
        "candidate_type": ctype,
        "priority_level": prio,
        "evidence_coverage": {0: "aucune", 1: "minimale", 2: "partielle", 3: "complete"}[n],
        "available_detectors": ";".join(avail),
        "flagging_detectors": ";".join(flagged),
        "detectors_disagree": bool(n >= 2 and 0 < k < n),
        "if_disagrees": if_disagrees,
    }


# --------------------------------------------------------------------------
# Chargement des résultats existants (lecture seule)
# --------------------------------------------------------------------------
def _to_flag(v) -> Optional[int]:
    if v is None or (isinstance(v, float) and np.isnan(v)) or v is pd.NA:
        return None
    if isinstance(v, str):
        s = v.strip().lower()
        if s in ("true", "1", "1.0"):
            return 1
        if s in ("false", "0", "0.0"):
            return 0
        if s in ("", "nan", "none"):
            return None
        raise ValueError(f"Booléen non reconnu: {v!r}")
    return int(bool(v))


def _check_unique(df: pd.DataFrame, name: str) -> pd.DataFrame:
    dup = df.index[df.index.duplicated()]
    if len(dup):
        raise ValueError(f"{name}: mois dupliqués {list(dup[:5])}")
    return df


def load_if(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    out = pd.DataFrame({
        "month": df["month"].astype(str),
        "flag": df["alert_if"].map(_to_flag),
        "if_score": df.get("if_score"),
        "if_threshold": df.get("if_threshold"),
    }).set_index("month")
    return _check_unique(out, f"IF ({path.name})")


def load_stl(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    flag = df["alert_stl"].map(_to_flag)
    not_eval = df["alert_level"].astype(str).eq("not_evaluated")
    flag = flag.where(~not_eval, None).astype(object)  # not_evaluated => indisponible
    out = pd.DataFrame({
        "month": df["month"].astype(str),
        "flag": flag,
        "stl_z": df["z_robust"],
        "stl_alert_level": df["alert_level"],
        "value_status": df["value_status"],
        "not_evaluated": not_eval,
    }).set_index("month")
    return _check_unique(out, f"STL ({path.name})")


def load_z(path: Path) -> pd.DataFrame:
    df = pd.read_excel(path, sheet_name=0)
    month = (df["Annee"].astype(int).astype(str) + "-"
             + df["Mois"].astype(int).astype(str).str.zfill(2))
    out = pd.DataFrame({
        "month": month,
        "flag": df["Anomalie"].map(_to_flag),
        "z_robust_value": df["Z_robuste"],
    }).set_index("month")
    return _check_unique(out, f"Z robuste ({path.name})")


# --------------------------------------------------------------------------
# Construction du tableau final
# --------------------------------------------------------------------------
def _unavailable_reason(det: str, month: str, src: pd.DataFrame) -> str:
    first, last = src.index.min(), src.index.max()
    if det == "IF":
        if month < first:
            return "IF: historique insuffisant, début de la période évaluée par IF"
        if month <= last:
            return "IF: mois non évalué, règle anti-fuite ou références exclues"
        return "IF: aucun résultat fourni après la fin de sa période"
    if det == "STL":
        if month in src.index and bool(src.at[month, "not_evaluated"]):
            return f"STL: non évalué, valeur {src.at[month, 'value_status']}"
        if month < first:
            return "STL: mois hors de la période d'entrée STL"
        return "STL: aucun résultat fourni"
    if month < first:
        return "Z robuste: mois avant le début de sa période"
    if month > last:
        return "Z robuste: aucun résultat fourni après la fin de sa période"
    return "Z robuste: aucun résultat pour ce mois"


def _explain(status: str, r: dict, flags: dict, reasons: Dict[str, str]) -> str:
    avail = [d for d in DETECTORS if flags[d] is not None]
    flagged = [d for d in avail if flags[d] == 1]
    silent = [d for d in avail if flags[d] == 0]
    miss = [d for d in DETECTORS if flags[d] is None]
    n = len(avail)

    def names(L):
        return " + ".join(DISPLAY[d] for d in L)

    def verb(L, pos="signalent", sing="signale"):
        return sing if len(L) == 1 else pos

    def reason(d):  # motif sans le préfixe « IF: » (déjà nommé dans la phrase)
        return reasons[d].split(": ", 1)[1]

    miss_txt = "; ".join(f"{DISPLAY[d]} ({reason(d)})" for d in miss)

    if status == "non_evaluable":
        return (f"Aucun détecteur disponible : {miss_txt}. Mois NON ÉVALUABLE : "
                "à ne pas interpréter comme normal.")
    if status == "anomalie_confirmee":
        txt = (f"{names(flagged)} {verb(flagged)} une anomalie : accord de deux familles "
               f"(IF + résidu) parmi {n} détecteur{'s' if n > 1 else ''} disponible{'s' if n > 1 else ''}.")
        if silent:
            txt += f" {names(silent)} {verb(silent, 'ne signalent pas', 'ne signale pas')}."
        if miss:
            txt += f" Indisponible : {miss_txt}."
        return txt + " Confirmation statistique, pas une preuve d'anomalie réelle."
    if status == "anomalie_candidate":
        ct = r["candidate_type"]
        if ct == "paire_STL_Z_IF_indispo":
            return ("STL et Z robuste signalent une anomalie ; IF indisponible "
                    f"({reason('IF')}) et non compté comme négatif. STL et Z étant de même "
                    "famille (résidu robuste), la détection reste à confirmer : candidate.")
        if ct == "paire_STL_Z_IF_silencieux":
            return ("STL et Z robuste signalent une anomalie mais IF, disponible, ne signale pas "
                    "(désaccord inter-familles) : candidate à examiner.")
        txt = f"Seul {DISPLAY[flagged[0]]} signale une anomalie"
        if silent:
            txt += f" ; {names(silent)} {verb(silent, 'ne signalent pas', 'ne signale pas')}"
        if miss:
            txt += f" ; indisponible : {miss_txt}"
        return txt + ". Signal non corroboré : candidate à examiner."
    # aucune_anomalie_detectee
    plural = "s" if n > 1 else ""
    txt = (f"Aucun des {n} détecteur{plural} disponible{plural} ({names(avail)}) "
           "ne signale d'anomalie" if n > 1 else
           f"Le seul détecteur disponible ({names(avail)}) ne signale pas d'anomalie")
    if miss:
        txt += f" ; indisponible : {miss_txt}"
    cov = r["evidence_coverage"]
    return txt + (f". Absence de signal, pas preuve de normalité (couverture {cov})."
                  + ("" if n >= 2 else " Un seul détecteur a jugé ce mois : confiance faible."))


def build_final(series: str, if_df: pd.DataFrame, stl_df: pd.DataFrame,
                z_df: pd.DataFrame) -> pd.DataFrame:
    sources = {"IF": if_df, "STL": stl_df, "Z": z_df}
    lo = min(s.index.min() for s in sources.values())
    hi = max(s.index.max() for s in sources.values())
    months = pd.period_range(lo, hi, freq="M").astype(str)
    label = SERIES[series]["label"]

    rows = []
    for m in months:
        flags: Dict[str, Optional[int]] = {}
        for det, src in sources.items():
            if m in src.index and src.at[m, "flag"] is not None and not pd.isna(src.at[m, "flag"]):
                flags[det] = int(src.at[m, "flag"])
            else:
                flags[det] = None
        reasons = {d: _unavailable_reason(d, m, sources[d]) for d in DETECTORS if flags[d] is None}
        fz = fuse_flags(flags)
        explanation = _explain(fz["final_status"], fz, flags, reasons)

        warns = []
        if (m in stl_df.index and flags["STL"] is not None
                and "proxy" in str(stl_df.at[m, "value_status"])):
            warns.append("serie_proxy_STL(valeur proxy, pas une consommation observée)")
        if COVID_WINDOW[0] <= m <= COVID_WINDOW[1]:
            warns.append("fenetre_COVID(2020-03..2020-06)")

        contributing = ";".join(DISPLAY[d] for d in DETECTORS if flags[d] is not None)
        if fz["final_status"] == "non_evaluable":
            contributing = ""
        elif len(contributing.split(";")) < 3:
            miss_names = ", ".join(DISPLAY[d] for d in DETECTORS if flags[d] is None)
            contributing += f" ({miss_names} indisponible)"

        def val(src, col, det):
            if flags[det] is None or m not in src.index:
                return np.nan
            return src.at[m, col]

        if_score = val(if_df, "if_score", "IF")
        if_thr = val(if_df, "if_threshold", "IF")
        rows.append({
            "date": f"{m}-01", "month": m, "type_serie": label,
            "if_available": flags["IF"] is not None, "if_anomaly": flags["IF"],
            "stl_available": flags["STL"] is not None, "stl_anomaly": flags["STL"],
            "z_robust_available": flags["Z"] is not None, "z_robust_anomaly": flags["Z"],
            "detectors_available": fz["detectors_available"],
            "detectors_anomalous": fz["detectors_anomalous"],
            "final_score": fz["final_score"], "final_status": fz["final_status"],
            "contributing_methods": contributing, "explanation": explanation,
            "candidate_type": fz["candidate_type"], "priority_level": fz["priority_level"],
            "evidence_coverage": fz["evidence_coverage"],
            "available_detectors": fz["available_detectors"],
            "flagging_detectors": fz["flagging_detectors"],
            "unavailable_detectors": ";".join(d for d in DETECTORS if flags[d] is None),
            "unavailable_reasons": " | ".join(reasons[d] for d in DETECTORS if d in reasons),
            "detectors_disagree": fz["detectors_disagree"], "if_disagrees": fz["if_disagrees"],
            "if_score": if_score, "if_threshold": if_thr,
            "if_margin": (if_score - if_thr) if not (pd.isna(if_score) or pd.isna(if_thr)) else np.nan,
            "stl_z": val(stl_df, "stl_z", "STL"),
            "stl_alert_level": val(stl_df, "stl_alert_level", "STL"),
            "z_robust_value": val(z_df, "z_robust_value", "Z"),
            "warnings": ";".join(warns),
        })
    out = pd.DataFrame(rows, columns=FINAL_COLUMNS)
    for c in ("if_anomaly", "stl_anomaly", "z_robust_anomaly", "priority_level"):
        out[c] = out[c].astype("Int64")  # vide (NA) = indisponible, jamais 0
    for c in ("if_score", "if_threshold", "if_margin", "stl_z", "z_robust_value"):
        out[c] = pd.to_numeric(out[c], errors="coerce").round(4)
    return out


# --------------------------------------------------------------------------
# Orchestration
# --------------------------------------------------------------------------
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run(m2_root: Path, out_dir: Path) -> Dict[str, pd.DataFrame]:
    out_dir.mkdir(parents=True, exist_ok=True)
    results, info = {}, {
        "fusion_version": FUSION_VERSION,
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "weights_final_score": {k: round(v, 4) for k, v in WEIGHTS.items()},
        "rule": "n=0 non_evaluable; IF=1 & k>=2 confirmee; k>=1 candidate; k=0 aucune_anomalie_detectee",
        "series": {},
    }
    for series, cfg in SERIES.items():
        paths = {k: m2_root / cfg[k] for k in ("if_csv", "stl_csv", "z_xlsx")}
        for k, p in paths.items():
            if not p.exists():
                raise FileNotFoundError(f"Fichier source introuvable ({k}): {p}")
        final = build_final(series, load_if(paths["if_csv"]), load_stl(paths["stl_csv"]),
                            load_z(paths["z_xlsx"]))
        dest = out_dir / cfg["out"]
        final.to_csv(dest, index=False)
        results[series] = final
        info["series"][series] = {
            "output": str(dest.name),
            "n_months": int(len(final)),
            "period": [final["month"].min(), final["month"].max()],
            "status_counts": final["final_status"].value_counts().to_dict(),
            "sources_sha256": {k: sha256(p) for k, p in paths.items()},
        }
    # Liste unique à transmettre au diagnostic : confirmées + candidates, triées par priorité
    cols = ["type_serie", "month", "final_status", "priority_level", "candidate_type",
            "flagging_detectors", "available_detectors", "unavailable_detectors",
            "detectors_disagree", "if_disagrees", "evidence_coverage", "stl_alert_level",
            "stl_z", "z_robust_value", "if_margin", "warnings", "explanation"]
    todo = pd.concat([df[df["final_status"].isin(["anomalie_confirmee", "anomalie_candidate"])]
                      for df in results.values()])
    todo = todo.sort_values(["priority_level", "type_serie", "month"])[cols]
    todo.to_csv(out_dir / "liste_anomalies_a_diagnostiquer.csv", index=False)
    info["to_diagnose"] = {"n_rows": int(len(todo)),
                           "by_series_status": {f"{a}|{b}": int(c) for (a, b), c in
                                                todo.groupby(["type_serie", "final_status"]).size().items()}}
    (out_dir / "run_info_fusion.json").write_text(json.dumps(info, indent=2, ensure_ascii=False))
    return results


def main(argv=None) -> int:
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--m2-root", type=Path, default=here.parent,
                    help="dossier M2 contenant M2_imen/, STL_decomposition/, z_robust/")
    ap.add_argument("--out-dir", type=Path, default=here / "output")
    args = ap.parse_args(argv)
    res = run(args.m2_root, args.out_dir)
    for s, df in res.items():
        print(f"[{s}] {len(df)} mois -> {df['final_status'].value_counts().to_dict()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
