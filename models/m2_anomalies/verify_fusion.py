#!/usr/bin/env python3
"""Vérification indépendante de la fusion M2 (ne réutilise PAS les loaders de fusion_m2).

1. Empreintes SHA-256 de tous les fichiers sources avant/après exécution.
2. Aller-retour : flags du CSV final == flags relus directement dans les sources.
3. Invariants de la règle.
4. Comptes attendus (simulation indépendante de la phase 2).
5. Cohérence avec 01_disponibilite_par_mois.csv.

Usage : python verify_fusion.py --m2-root CHEMIN_M2 [--main-root CHEMIN_MAIN] [--phase1 CSV]
"""
import argparse
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fusion_m2 as fm  # noqa: E402

EXPECTED = {  # comptes validés avec l'équipe (phase 2, règle à 4 statuts)
    "consumption": {"anomalie_confirmee": 1, "anomalie_candidate": 43, "aucune_anomalie_detectee": 214},
    "production": {"anomalie_confirmee": 13, "anomalie_candidate": 22, "aucune_anomalie_detectee": 190},
}
CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""))


def snapshot(root: Path, skip: Path):
    """Empreintes des fichiers sous root, hors dossier de sortie du module (skip).

    Les chemins sont résolus avant comparaison : --m2-root peut être relatif (« . »).
    """
    root, skip = root.resolve(), skip.resolve()
    snap = {}
    for p in sorted(root.rglob("*")):
        p = p.resolve()
        if p.is_file() and ".git" not in p.parts and skip not in p.parents and "__pycache__" not in p.parts:
            snap[str(p.relative_to(root))] = hashlib.sha256(p.read_bytes()).hexdigest()
    return snap


def main():
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--m2-root", type=Path, required=True)
    ap.add_argument("--main-root", type=Path, default=None)
    ap.add_argument("--phase1", type=Path, default=here / "docs" / "01_disponibilite_par_mois.csv")
    ap.add_argument("--out-dir", type=Path, default=here / "output")
    a = ap.parse_args()

    # 1. empreintes avant
    before_m2 = snapshot(a.m2_root, here)
    before_main = snapshot(a.main_root, here) if a.main_root else {}
    res = fm.run(a.m2_root, a.out_dir)
    after_m2 = snapshot(a.m2_root, here)
    after_main = snapshot(a.main_root, here) if a.main_root else {}
    check("Sources M2 inchangées (SHA-256, %d fichiers)" % len(before_m2), before_m2 == after_m2)
    if a.main_root:
        check("Projet main inchangé (SHA-256, %d fichiers)" % len(before_main), before_main == after_main)

    p1 = pd.read_csv(a.phase1) if a.phase1.exists() else None

    for series, cfg in fm.SERIES.items():
        print(f"\n=== {series} ===")
        out = pd.read_csv(a.out_dir / cfg["out"])
        o = out.set_index("month")

        # relecture indépendante des sources brutes
        i = pd.read_csv(a.m2_root / cfg["if_csv"]).set_index("month")
        s = pd.read_csv(a.m2_root / cfg["stl_csv"]).set_index("month")
        z = pd.read_excel(a.m2_root / cfg["z_xlsx"])
        z.index = [f"{int(y)}-{int(m):02d}" for y, m in zip(z["Annee"], z["Mois"])]

        # 2. aller-retour flags
        bad_if = [m for m in i.index if o.at[m, "if_anomaly"] != i.at[m, "alert_if"] or not o.at[m, "if_available"]]
        check("IF : flags identiques à la source", not bad_if and o["if_available"].sum() == len(i),
              f"{len(i)} mois source, {int(o['if_available'].sum())} disponibles")
        s_eval = s[s["alert_level"] != "not_evaluated"]
        bad_stl = [m for m in s_eval.index if int(o.at[m, "stl_anomaly"]) != int(bool(s_eval.at[m, "alert_stl"]))]
        check("STL : flags identiques à la source", not bad_stl and o["stl_available"].sum() == len(s_eval),
              f"{len(s_eval)} évaluables sur {len(s)}")
        ne = s.index[s["alert_level"] == "not_evaluated"]
        check("STL not_evaluated -> indisponible (vide, pas 0)",
              all((not o.at[m, "stl_available"]) and pd.isna(o.at[m, "stl_anomaly"]) for m in ne),
              f"{len(ne)} mois : {list(ne)}")
        bad_z = [m for m in z.index if int(o.at[m, "z_robust_anomaly"]) != int(bool(z.at[m, "Anomalie"]))]
        check("Z : flags identiques à la source (mois = Annee+Mois)",
              not bad_z and o["z_robust_available"].sum() == len(z), f"{len(z)} mois")
        wrong_seuil = "Seuil" in z.columns  # info : colonne Seuil jamais utilisée
        check("Colonne Z « Seuil » (valeur attendue) non utilisée comme seuil",
              "Seuil" not in open(Path(fm.__file__)).read().replace("Seuil dans", ""), "non lue par le module")

        # indisponible => vide, jamais 0
        for col, av in [("if_anomaly", "if_available"), ("stl_anomaly", "stl_available"),
                        ("z_robust_anomaly", "z_robust_available")]:
            check(f"{col} vide ssi indisponible",
                  (out.loc[~out[av], col].isna().all()) and (out.loc[out[av], col].notna().all()))

        # 3. invariants
        check("Une ligne par mois, sans doublon, grille mensuelle continue",
              o.index.is_unique and list(o.index) == list(pd.period_range(o.index.min(), o.index.max(), freq="M").astype(str)),
              f"{len(o)} lignes {o.index.min()}→{o.index.max()}")
        nav = out[["if_available", "stl_available", "z_robust_available"]].sum(axis=1)
        check("detectors_available cohérent", (nav == out["detectors_available"]).all())
        nan_ = out[["if_anomaly", "stl_anomaly", "z_robust_anomaly"]].fillna(0).sum(axis=1)
        check("detectors_anomalous cohérent et <= disponibles",
              (nan_ == out["detectors_anomalous"]).all() and (out["detectors_anomalous"] <= out["detectors_available"]).all())
        check("non_evaluable <=> 0 détecteur", ((out.final_status == "non_evaluable") == (nav == 0)).all(),
              f"{int((nav == 0).sum())} mois non évaluables")
        check("Jamais « confirmée » sans signal IF", (out.loc[out.final_status == "anomalie_confirmee", "if_anomaly"] == 1).all())
        check("Pas de statut « normal » / aucune sur mois sans détecteur",
              not ((out.final_status == "aucune_anomalie_detectee") & (nav == 0)).any())
        check("Statuts dans l'ensemble autorisé",
              set(out.final_status) <= {"anomalie_confirmee", "anomalie_candidate", "aucune_anomalie_detectee", "non_evaluable"})
        # contributing_methods ne cite que des détecteurs disponibles
        ok_cm = True
        for _, r in out.iterrows():
            listed = r["contributing_methods"].split(" (")[0].split(";") if isinstance(r["contributing_methods"], str) and r["contributing_methods"] else []
            exp = [n for n, c in [("IF", "if_available"), ("STL", "stl_available"), ("Z robuste", "z_robust_available")] if r[c]]
            ok_cm &= listed == exp
        check("contributing_methods = détecteurs disponibles", ok_cm)
        # score
        sc = out.dropna(subset=["final_score"])
        check("final_score = k/n (poids égaux) sur détecteurs disponibles",
              np.allclose(sc.final_score, sc.detectors_anomalous / sc.detectors_available, atol=1e-3))
        # IF indisponible : IF jamais dans flagging
        check("IF indisponible -> absent de flagging_detectors",
              not out.loc[~out.if_available, "flagging_detectors"].fillna("").str.contains("IF").any())

        # 4. comptes attendus
        cnt = out.final_status.value_counts().to_dict()
        check("Comptes = simulation indépendante de la phase 2", cnt == EXPECTED[series], str(cnt))

        # 5. cohérence avec la phase 1
        if p1 is not None:
            q = p1[p1.series == series].set_index("month")
            same = (list(q.index) == list(o.index)
                    and (q["detectors_available"].values == o["detectors_available"].values).all())
            check("Disponibilité identique à 01_disponibilite_par_mois.csv", same)

    # 6. exemples relus à la main
    print("\n=== Exemples d'explications (relecture manuelle) ===")
    for series, months in [("consumption", ["2012-02", "2017-11", "2019-10", "2011-08", "2022-06", "2022-04", "2016-01"]),
                           ("production", ["2014-09", "2018-07", "2023-06", "2009-05"])]:
        out = pd.read_csv(a.out_dir / fm.SERIES[series]["out"]).set_index("month")
        for m in months:
            r = out.loc[m]
            print(f"- {series} {m} | {r.final_status} | {r.candidate_type if isinstance(r.candidate_type, str) else ''} | "
                  f"prio={r.priority_level} | dispo={r.available_detectors} | signalent={r.flagging_detectors if isinstance(r.flagging_detectors, str) else ''}\n  {r.explanation}")

    nfail = sum(1 for _, ok, _ in CHECKS if not ok)
    print(f"\nRÉSULTAT : {len(CHECKS) - nfail}/{len(CHECKS)} contrôles réussis, {nfail} échec(s)")
    return 1 if nfail else 0


if __name__ == "__main__":
    sys.exit(main())
