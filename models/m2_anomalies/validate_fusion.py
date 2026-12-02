#!/usr/bin/env python3
"""Validation de cohérence de la fusion M2 (étape 4).

IMPORTANT : aucune vérité terrain n'est disponible. Ce script mesure la STABILITÉ
et la COHÉRENCE de la fusion (sensibilité aux seuils, accord entre détecteurs,
fenêtre COVID), jamais une précision/rappel réels.

Entrées : CSV finaux (fusion/output) + sources M2 (pour les variantes de seuils).
Sorties : fusion/output/validation/*.csv et validation_summary.json

Usage : python validate_fusion.py --m2-root CHEMIN_M2
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fusion_m2 as fm  # noqa: E402

LABEL = {"consumption": "consommation", "production": "production"}
STATUS_ORDER = ["anomalie_confirmee", "anomalie_candidate", "aucune_anomalie_detectee", "non_evaluable"]


def load_inputs(m2: Path, out: Path, series: str) -> pd.DataFrame:
    """Final + colonnes brutes nécessaires aux variantes (IF c02/c10, z, niveau STL)."""
    cfg = fm.SERIES[series]
    fin = pd.read_csv(out / cfg["out"]).set_index("month")
    i = pd.read_csv(m2 / cfg["if_csv"]).set_index("month")
    fin["alert_if_c02"] = i["alert_if_c02"]
    fin["alert_if_c10"] = i["alert_if_c10"]
    fin["alert_if_c05"] = i["alert_if"]
    return fin


def variant_flags(fin: pd.DataFrame, v: dict) -> pd.DataFrame:
    """Recalcule les flags par détecteur selon la variante (NaN = indisponible)."""
    f = pd.DataFrame(index=fin.index)
    ifc = {"c02": "alert_if_c02", "c05": "alert_if_c05", "c10": "alert_if_c10"}[v["if"]]
    f["IF"] = np.where(fin["if_available"], fin[ifc], np.nan)
    stl_flag = (fin["stl_alert_level"].isin(["medium", "strong"]) if v["stl"] == "medium"
                else fin["stl_alert_level"].eq("strong"))
    f["STL"] = np.where(fin["stl_available"], stl_flag.astype(float), np.nan)
    f["Z"] = np.where(fin["z_robust_available"], (fin["z_robust_value"].abs() > v["z"]).astype(float), np.nan)
    return f


def fuse_variant(flags: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for m, r in flags.iterrows():
        d = {k: (None if pd.isna(r[k]) else int(r[k])) for k in fm.DETECTORS}
        res = fm.fuse_flags(d)
        rows.append({"month": m, "status": res["final_status"], "ctype": res["candidate_type"]})
    return pd.DataFrame(rows).set_index("month")


VARIANTS = {
    "base (IF c=5%, STL medium, Z>3,5)": dict(**{"if": "c05"}, stl="medium", z=3.5),
    "STL strong seul (|z|>3)": dict(**{"if": "c05"}, stl="strong", z=3.5),
    "IF budget 2 %": dict(**{"if": "c02"}, stl="medium", z=3.5),
    "IF budget 10 %": dict(**{"if": "c10"}, stl="medium", z=3.5),
    "Z |z|>3,0": dict(**{"if": "c05"}, stl="medium", z=3.0),
    "Z |z|>4,0": dict(**{"if": "c05"}, stl="medium", z=4.0),
    "STRICT (IF 2 %, STL strong, Z>4)": dict(**{"if": "c02"}, stl="strong", z=4.0),
    "PERMISSIF (IF 10 %, STL medium, Z>3)": dict(**{"if": "c10"}, stl="medium", z=3.0),
}


def kappa(a: pd.Series, b: pd.Series) -> float:
    a, b = a.astype(bool), b.astype(bool)
    po = (a == b).mean()
    pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return float((po - pe) / (1 - pe)) if pe < 1 else np.nan


def main():
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--m2-root", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, default=here / "output")
    a = ap.parse_args()
    vdir = a.out_dir / "validation"
    vdir.mkdir(parents=True, exist_ok=True)
    summary = {}

    sens_rows, core_rows = [], []
    for series in fm.SERIES:
        fin = load_inputs(a.m2_root, a.out_dir, series)
        res = {}
        for name, v in VARIANTS.items():
            res[name] = fuse_variant(variant_flags(fin, v))
        base = res["base (IF c=5%, STL medium, Z>3,5)"]
        # cohérence : la variante « base » recalculée == CSV final
        same = (base["status"] == fin["final_status"]).all()
        summary[f"{series}_base_recompute_equals_final"] = bool(same)
        b_anom = set(base.index[base.status.isin(["anomalie_confirmee", "anomalie_candidate"])])
        b_conf = set(base.index[base.status == "anomalie_confirmee"])
        anom_sets, conf_sets = {}, {}
        for name, r in res.items():
            anom = set(r.index[r.status.isin(["anomalie_confirmee", "anomalie_candidate"])])
            conf = set(r.index[r.status == "anomalie_confirmee"])
            anom_sets[name], conf_sets[name] = anom, conf
            cnt = r.status.value_counts()
            sens_rows.append({
                "type_serie": LABEL[series], "variante": name,
                "confirmees": int(cnt.get("anomalie_confirmee", 0)),
                "candidates": int(cnt.get("anomalie_candidate", 0)),
                "aucune": int(cnt.get("aucune_anomalie_detectee", 0)),
                "non_evaluables": int(cnt.get("non_evaluable", 0)),
                "mois_a_diagnostiquer": len(anom),
                "jaccard_vs_base_(confirmees+candidates)": round(len(anom & b_anom) / max(len(anom | b_anom), 1), 3),
                "confirmees_base_toujours_confirmees": f"{len(conf & b_conf)}/{len(b_conf)}",
                "confirmees_base_toujours_signalees": f"{len(anom & b_conf)}/{len(b_conf)}",
            })
        core_anom = set.intersection(*anom_sets.values())
        core_conf = set.intersection(*conf_sets.values())
        union_anom = set.union(*anom_sets.values())
        core_rows.append({
            "type_serie": LABEL[series],
            "mois_signales_dans_les_8_variantes": len(core_anom),
            "mois_confirmes_dans_les_8_variantes": len(core_conf),
            "mois_signales_dans_au_moins_une_variante": len(union_anom),
            "noyau_robuste": ";".join(sorted(core_anom)),
            "confirmees_robustes": ";".join(sorted(core_conf)),
        })
        # confirmées de base qui changent de statut dans au moins une variante
        chg = []
        for m in sorted(b_conf):
            worst = [(n, res[n].at[m, "status"]) for n in res if res[n].at[m, "status"] != "anomalie_confirmee"]
            chg.append({"type_serie": LABEL[series], "month": m,
                        "variantes_ou_plus_confirmee": " | ".join(f"{n}→{s}" for n, s in worst)})
        pd.DataFrame(chg).to_csv(vdir / f"fragilite_confirmees_{series}.csv", index=False)

    sens = pd.DataFrame(sens_rows)
    sens.to_csv(vdir / "sensibilite_seuils.csv", index=False)
    pd.DataFrame(core_rows).to_csv(vdir / "noyau_robuste.csv", index=False)

    # --- cohérence des seuils hérités (flags reproductibles à partir des valeurs ?) -----------
    chk = []
    for series in fm.SERIES:
        fin = load_inputs(a.m2_root, a.out_dir, series)
        z = fin[fin.z_robust_available]
        zrep = (z.z_robust_value.abs() > 3.5).astype(int)
        s = fin[fin.stl_available]
        srep = (s.stl_z.abs() > 2).astype(int)
        strong = (s.stl_z.abs() > 3)
        chk.append({"type_serie": LABEL[series],
                    "Z: |Z|>3,5 reproduit Anomalie": f"{int((zrep == z.z_robust_anomaly).sum())}/{len(z)}",
                    "STL: |z|>2 reproduit alert_stl": f"{int((srep == s.stl_anomaly).sum())}/{len(s)}",
                    "STL: |z|>3 <=> niveau strong": f"{int((strong == s.stl_alert_level.eq('strong')).sum())}/{len(s)}"})
    pd.DataFrame(chk).to_csv(vdir / "coherence_seuils_herites.csv", index=False)

    # --- accords entre détecteurs ---------------------------------------------------------------
    agr = []
    combos = []
    for series in fm.SERIES:
        fin = load_inputs(a.m2_root, a.out_dir, series)
        c3 = fin[fin.detectors_available == 3]
        c2 = fin[fin.stl_available & fin.z_robust_available]
        for (x, y, d, tag) in [("if_anomaly", "stl_anomaly", c3, "IF-STL (3 dispo)"),
                               ("if_anomaly", "z_robust_anomaly", c3, "IF-Z (3 dispo)"),
                               ("stl_anomaly", "z_robust_anomaly", c3, "STL-Z (3 dispo)"),
                               ("stl_anomaly", "z_robust_anomaly", c2, "STL-Z (tous mois communs)")]:
            A, B = d[x].astype(bool), d[y].astype(bool)
            agr.append({"type_serie": LABEL[series], "paire": tag, "n_mois": len(d),
                        "flags_A": int(A.sum()), "flags_B": int(B.sum()), "les_deux": int((A & B).sum()),
                        "jaccard": round((A & B).sum() / max((A | B).sum(), 1), 3),
                        "kappa": round(kappa(A, B), 3)})
        # combinaisons de signaux sur mois à 3 détecteurs
        pat = c3.apply(lambda r: "+".join(n for n, c in [("IF", "if_anomaly"), ("STL", "stl_anomaly"), ("Z", "z_robust_anomaly")] if r[c] == 1) or "aucun", axis=1)
        for k, v in pat.value_counts().items():
            combos.append({"type_serie": LABEL[series], "combinaison_signalants": k, "n_mois": int(v), "sur_n_mois_3_detecteurs": len(c3)})
    pd.DataFrame(agr).to_csv(vdir / "accords_detecteurs.csv", index=False)
    pd.DataFrame(combos).to_csv(vdir / "combinaisons_signaux.csv", index=False)

    # --- COVID ----------------------------------------------------------------------------------
    cov = []
    for series in fm.SERIES:
        fin = pd.read_csv(a.out_dir / fm.SERIES[series]["out"]).set_index("month")
        for m in ["2020-02", "2020-03", "2020-04", "2020-05", "2020-06", "2020-07"]:
            r = fin.loc[m]
            cov.append({"type_serie": LABEL[series], "month": m, "final_status": r.final_status,
                        "candidate_type": r.candidate_type if isinstance(r.candidate_type, str) else "",
                        "signalants": r.flagging_detectors if isinstance(r.flagging_detectors, str) else "",
                        "disponibles": r.available_detectors, "stl_z": r.stl_z, "z_robust": r.z_robust_value})
    pd.DataFrame(cov).to_csv(vdir / "covid_2020.csv", index=False)

    # --- consommation vs production -------------------------------------------------------------
    cmp_rows = []
    for series in fm.SERIES:
        fin = pd.read_csv(a.out_dir / fm.SERIES[series]["out"])
        ev = fin[fin.detectors_available > 0]
        ev3 = fin[fin.detectors_available == 3]
        cnt = fin.final_status.value_counts()
        cmp_rows.append({
            "type_serie": LABEL[series], "mois": len(fin), "mois_3_detecteurs": len(ev3),
            "confirmees": int(cnt.get("anomalie_confirmee", 0)), "candidates": int(cnt.get("anomalie_candidate", 0)),
            "taux_signal_(conf+cand)/mois_evaluables_%": round(100 * fin.final_status.isin(["anomalie_confirmee", "anomalie_candidate"]).sum() / len(ev), 1),
            "taux_confirmees_sur_mois_3_detecteurs_%": round(100 * (ev3.final_status == "anomalie_confirmee").sum() / max(len(ev3), 1), 1),
            "taux_signal_IF_%": round(100 * fin.loc[fin.if_available, "if_anomaly"].mean(), 1),
            "taux_signal_STL_%": round(100 * fin.loc[fin.stl_available, "stl_anomaly"].mean(), 1),
            "taux_signal_Z_%": round(100 * fin.loc[fin.z_robust_available, "z_robust_anomaly"].mean(), 1),
        })
    pd.DataFrame(cmp_rows).to_csv(vdir / "conso_vs_prod.csv", index=False)

    # --- exploratoire : contexte calendrier/météo des mois signalés (hypothèses, pas validation) -----
    expl = []
    for series in fm.SERIES:
        s = pd.read_csv(a.m2_root / fm.SERIES[series]["stl_csv"]).set_index("month")
        fin = pd.read_csv(a.out_dir / fm.SERIES[series]["out"]).set_index("month")
        d = fin.join(s[["m1_master_ramadan_share", "m1_master_heatwave_days", "m1_master_covid_stringency"]], how="inner")
        d["signal"] = d.final_status.isin(["anomalie_confirmee", "anomalie_candidate"])
        for col in ["m1_master_ramadan_share", "m1_master_heatwave_days", "m1_master_covid_stringency"]:
            g1, g0 = d.loc[d.signal, col].dropna(), d.loc[~d.signal, col].dropna()
            if len(g1) > 3 and len(g0) > 3:
                p = stats.mannwhitneyu(g1, g0).pvalue
                expl.append({"type_serie": LABEL[series], "variable": col.replace("m1_master_", ""),
                             "mediane_mois_signales": round(float(g1.median()), 3), "mediane_autres": round(float(g0.median()), 3),
                             "n_signales": len(g1), "n_autres": len(g0), "p_mann_whitney_brut": round(float(p), 4)})
        # saisonnalité des candidats par détecteur unique
        cand = fin[fin.final_status == "anomalie_candidate"].copy()
        cand["mois_de_annee"] = cand.index.str[5:].astype(int)
        cand["type"] = cand.candidate_type
        tab = cand.groupby(["type", "mois_de_annee"]).size().unstack(fill_value=0)
        tab.to_csv(vdir / f"candidates_par_mois_calendaire_{series}.csv")
    pd.DataFrame(expl).to_csv(vdir / "exploratoire_contexte.csv", index=False)

    # --- hétéroscédasticité saisonnière : z calculés sur des résidus RELATIFS (%) -------------------
    # Diagnostic uniquement : les détecteurs originaux ne sont pas modifiés.
    def rz(x):  # z robuste global, même formule que STL et Z (0,6745 (r - médiane) / MAD)
        x = pd.Series(x, dtype=float)
        mad = np.median(np.abs(x.dropna() - x.dropna().median()))
        return 0.6745 * (x - x.median()) / mad

    het_rows, het_status = [], []
    for series in fm.SERIES:
        cfg = fm.SERIES[series]
        fin = load_inputs(a.m2_root, a.out_dir, series)
        stl = pd.read_csv(a.m2_root / cfg["stl_csv"]).set_index("month")
        stl = stl[stl["alert_level"] != "not_evaluated"]
        zraw = pd.read_excel(a.m2_root / cfg["z_xlsx"])
        zraw.index = [f"{int(y)}-{int(m):02d}" for y, m in zip(zraw["Annee"], zraw["Mois"])]
        # reproductibilité des formules (global)
        summary[f"{series}_stl_z_reproduit_par_formule_GWh"] = bool(np.allclose(rz(stl["residual_gwh"]), stl["z_robust"], atol=1e-3))
        summary[f"{series}_z_reproduit_par_formule_Residu"] = bool(np.allclose(rz(zraw["Residu"]), zraw["Z_robuste"], atol=1e-3))
        # variante en % : STL sur residual_pct, Z sur Residu/Seuil
        z_pct = rz(zraw["Residu"] / zraw["Seuil"] * 100)
        s_pct = rz(stl["residual_pct"])
        f2 = fin.copy()
        f2["stl_pct_flag"] = np.where(f2["stl_available"], (s_pct.reindex(f2.index).abs() > 2).astype(float), np.nan)
        f2["z_pct_flag"] = np.where(f2["z_robust_available"], (z_pct.reindex(f2.index).abs() > 3.5).astype(float), np.nan)
        flags = pd.DataFrame({"IF": np.where(f2["if_available"], f2["alert_if_c05"], np.nan),
                              "STL": f2["stl_pct_flag"], "Z": f2["z_pct_flag"]}, index=f2.index)
        r_pct = fuse_variant(flags)
        base_sig = set(fin.index[fin.final_status.isin(["anomalie_confirmee", "anomalie_candidate"])])
        pct_sig = set(r_pct.index[r_pct.status.isin(["anomalie_confirmee", "anomalie_candidate"])])
        base_conf = set(fin.index[fin.final_status == "anomalie_confirmee"])
        cnt = r_pct.status.value_counts()
        # taux d'alerte été / hors été, GWh vs %
        mo = pd.Series(fin.index.str[5:].astype(int), index=fin.index)
        summer = mo.between(6, 8)
        def rate(col, mask_avail):
            v = col[mask_avail]
            return round(100 * v[summer[mask_avail]].mean(), 1), round(100 * v[~summer[mask_avail]].mean(), 1)
        st_av, z_av = f2["stl_available"], f2["z_robust_available"]
        o_s, o_h = rate(f2["stl_anomaly"].astype(float), st_av)
        p_s, p_h = rate(f2["stl_pct_flag"], st_av)
        zo_s, zo_h = rate(f2["z_robust_anomaly"].astype(float), z_av)
        zp_s, zp_h = rate(f2["z_pct_flag"], z_av)
        obs = stl[stl["value_status"] == "observed"]
        mad = lambda x: 1.4826 * np.median(np.abs(x - np.median(x)))  # noqa: E731
        sm = obs.index.str[5:].astype(int).isin([6, 7, 8])
        het_rows.append({
            "type_serie": LABEL[series],
            "MAD_residu_GWh_ete": round(mad(obs.loc[sm, "residual_gwh"]), 1), "MAD_residu_GWh_hors_ete": round(mad(obs.loc[~sm, "residual_gwh"]), 1),
            "MAD_residu_pct_ete": round(mad(obs.loc[sm, "residual_pct"]), 2), "MAD_residu_pct_hors_ete": round(mad(obs.loc[~sm, "residual_pct"]), 2),
            "STL_taux_alerte_ete_%_GWh": o_s, "STL_taux_alerte_hors_ete_%_GWh": o_h,
            "STL_taux_alerte_ete_%_pct": p_s, "STL_taux_alerte_hors_ete_%_pct": p_h,
            "Z_taux_alerte_ete_%_GWh": zo_s, "Z_taux_alerte_hors_ete_%_GWh": zo_h,
            "Z_taux_alerte_ete_%_pct": zp_s, "Z_taux_alerte_hors_ete_%_pct": zp_h,
            "part_mois_signales_jun_aout_base_%": round(100 * np.mean([int(m[5:]) in (6, 7, 8) for m in base_sig]), 1),
            "part_mois_signales_jun_aout_variante_pct_%": round(100 * np.mean([int(m[5:]) in (6, 7, 8) for m in pct_sig]), 1) if pct_sig else np.nan,
            "confirmees_variante_pct": int(cnt.get("anomalie_confirmee", 0)), "candidates_variante_pct": int(cnt.get("anomalie_candidate", 0)),
            "jaccard_vs_base": round(len(base_sig & pct_sig) / max(len(base_sig | pct_sig), 1), 3),
            "confirmees_base_toujours_signalees_en_pct": f"{len(base_conf & pct_sig)}/{len(base_conf)}",
        })
        for m in sorted(base_sig | pct_sig):
            het_status.append({"type_serie": LABEL[series], "month": m,
                               "statut_base": fin.at[m, "final_status"] if m in base_sig else "aucune_anomalie_detectee",
                               "statut_variante_pct": r_pct.at[m, "status"]})
    pd.DataFrame(het_rows).to_csv(vdir / "heteroscedasticite_saisonniere.csv", index=False)
    pd.DataFrame(het_status).to_csv(vdir / "heteroscedasticite_statuts_par_mois.csv", index=False)

    (vdir / "validation_summary.json").write_text(json.dumps(summary, indent=2))
    pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_colwidth", 60)
    for f in ["coherence_seuils_herites", "sensibilite_seuils", "noyau_robuste", "accords_detecteurs", "combinaisons_signaux",
              "covid_2020", "conso_vs_prod", "exploratoire_contexte", "heteroscedasticite_saisonniere"]:
        print(f"\n##### {f}")
        print(pd.read_csv(vdir / f"{f}.csv").to_string(index=False))
    print("\n", summary)


if __name__ == "__main__":
    main()
