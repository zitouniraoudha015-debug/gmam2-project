"""Calcule valeurs attendues et residus (causaux) pour la consommation et la production.

residu = valeur_reelle - valeur_attendue      (>0 : au-dessus de la reference)
residu_pct = 100 * residu / valeur_attendue   (comparable entre periodes de niveaux differents)

Usage (depuis le dossier M2_imen/) :  python src/residuals.py
Entrees : data/processed/*_monthly_clean.csv (produits par data_validation.py)
Sorties : results/csv/residus_consommation.csv, residus_production.csv,
          results/figures/expected_vs_actual.png
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from expected_values import causal_expected, seasonal_naive

ROOT = Path(__file__).resolve().parents[1]
PROC, OUT_CSV, OUT_FIG = ROOT / "data/processed", ROOT / "results/csv", ROOT / "results/figures"

FLAG_COLS = ["data_flag", "provenance_flag", "data_note"]


def load(name: str, col: str):
    """Renvoie (serie, flags). Les flags (imputed_value / suspect_value / provenance) viennent de data_validation.py :
    il n'y a plus de listes de mois ecrites en dur."""
    df = pd.read_csv(PROC / name, parse_dates=["date"], keep_default_na=False)
    df = df.set_index("date")
    return df[col].astype(float), df[FLAG_COLS].copy()


def build(x: pd.Series, flags: pd.DataFrame) -> pd.DataFrame:
    """flags : DataFrame indexe par date avec les colonnes FLAG_COLS (cf. data_validation.py)."""
    res = causal_expected(x)
    out = pd.DataFrame({"actual": x, "expected": res["expected"], "n_ref_years": res["n_ref_years"]})
    out["residual"] = out["actual"] - out["expected"]
    out["residual_pct"] = 100 * out["residual"] / out["expected"]
    for c in FLAG_COLS:
        out[c] = flags[c].reindex(out.index).fillna("ok" if c != "data_note" else "")
    # la reference est "contaminee" si l'un des mois du meme numero des 1-3 annees precedentes est douteux
    bad = set(out.index[out["data_flag"] != "ok"].strftime("%Y-%m"))
    out["reference_uses_flagged"] = [
        any((d - pd.DateOffset(years=k)).strftime("%Y-%m") in bad for k in (1, 2, 3)) for d in out.index]
    return out


def leakage_test(x: pd.Series, out: pd.DataFrame, every: int = 6) -> None:
    """Prouve l'absence de fuite : attendu(t) ne change pas si x[t] et le futur sont modifies."""
    for i in range(36, len(x), every):
        tampered = x.copy()
        tampered.iloc[i:] = 1e9                              # x[t] et tout le futur deviennent absurdes
        e = causal_expected(tampered)["expected"].iloc[i]
        assert np.isclose(e, out["expected"].iloc[i], equal_nan=True), f"FUITE detectee en {x.index[i]:%Y-%m}"


def summarize(name: str, x: pd.Series, out: pd.DataFrame) -> None:
    ok = out["expected"].notna() & (out["data_flag"] == "ok") & ~out["reference_uses_flagged"]
    naive = seasonal_naive(x)
    e_m = (out.loc[ok, "actual"] - out.loc[ok, "expected"]).abs()
    e_n = (out.loc[ok, "actual"] - naive[ok]).abs()
    mape = lambda e: 100 * (e / out.loc[ok, "actual"]).mean()
    r = out.loc[ok, "residual_pct"]
    mad = 1.4826 * np.median(np.abs(r - np.median(r)))
    print(f"\n=== {name} ===")
    print(f"mois total {len(x)} | evaluables (attendu defini) {out.expected.notna().sum()} | "
          f"evaluables 'propres' {ok.sum()}")
    print(f"MAPE methode causale : {mape(e_m):.2f}%   |   MAPE baseline 'meme mois an dernier' : {mape(e_n):.2f}%")
    print(f"residu_pct : mediane {r.median():+.2f}% | ecart-type robuste (MAD) {mad:.2f}% | min {r.min():+.1f}% | max {r.max():+.1f}%")


def main() -> None:
    OUT_CSV.mkdir(parents=True, exist_ok=True); OUT_FIG.mkdir(parents=True, exist_ok=True)
    xc, fc = load("consommation_monthly_clean.csv", "conso_gwh_clean")
    xp, fp = load("production_monthly_clean.csv", "production_gwh_clean")
    oc = build(xc, fc)
    op = build(xp, fp)
    leakage_test(xc, oc); leakage_test(xp, op)
    print("Test anti-fuite : OK (attendu(t) inchange si x[t] et le futur sont remplaces par 1e9)")
    summarize("Consommation", xc, oc); summarize("Production", xp, op)
    oc.round(3).rename_axis("date").to_csv(OUT_CSV / "residus_consommation.csv")
    op.round(3).rename_axis("date").to_csv(OUT_CSV / "residus_production.csv")

    fig, ax = plt.subplots(2, 2, figsize=(15, 8), sharex="col")
    for j, (nm, o) in enumerate([("Consommation", oc), ("Production", op)]):
        ax[0, j].plot(o.index, o.actual, lw=1, label="reel"); ax[0, j].plot(o.index, o.expected, lw=1, label="attendu (causal)")
        ax[0, j].set_title(f"{nm} (GWh)"); ax[0, j].legend()
        ax[1, j].plot(o.index, o.residual_pct, lw=1, color="gray"); ax[1, j].axhline(0, color="k", lw=.5)
        f = o[o.data_flag != "ok"]; ax[1, j].scatter(f.index, f.residual_pct, color="red", s=18, label="mois traite/douteux (data_flag)")
        ax[1, j].set_title(f"Residu relatif (%) - {nm}"); ax[1, j].legend()
    plt.tight_layout(); plt.savefig(OUT_FIG / "expected_vs_actual.png", dpi=110)


if __name__ == "__main__":
    main()