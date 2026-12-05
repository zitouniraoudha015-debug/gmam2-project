"""Nettoyage tracable des series mensuelles d'electricite (Model 2).

Entrees (jamais modifiees) :
  data/external/dataset_consommation_2005_03-2022_sources.xlsx   (consommation, GWh)
  data/external/production_final_INS.csv                         (production, GWh)
Sorties (data/processed/) :
  consommation_monthly_clean.csv  -> date, conso_gwh_clean, data_flag, provenance_flag, data_note, source, raw_row
  production_monthly_clean.csv    -> date, production_gwh_clean, data_flag, provenance_flag, data_note, source, raw_row

Regles :
1. Une valeur de consommation <= 0 ou > 5 x la mediane de son annee est consideree
   comme invalide (impossible / implausible) et remplacee (data_flag = imputed_value).
2. Remplacement = moyenne du MEME mois de l'annee precedente et de l'annee suivante.
   Methode RETROSPECTIVE (elle utilise l'annee suivante) : reparation de donnees, pas detection temps reel.
3. Les valeurs seulement suspectes (rapport a la mediane annuelle hors [0.70, 1.35])
   sont CONSERVEES (data_flag = suspect_value).
4. La production n'a aucune valeur invalide : elle est recopiee telle quelle.
5. provenance_flag : signale des problemes de PROVENANCE, sans modifier la valeur :
     non_raw_precision  : valeur de consommation avec plus de 2 decimales (les autres valeurs du fichier
                          en ont <= 2 : valeur probablement calculee/estimee, source primaire a retrouver) ;
     provisional_ins    : valeur issue d'un bulletin INS marque provisoire ;
     source_missing     : production sans source indiquee dans le fichier brut.
6. data_note : un mois imputed/suspect dont un mois voisin est aussi imputed/suspect est note
   (HYPOTHESE NON VERIFIEE : erreur de report entre mois voisins).
7. Chaque modification est affichee dans la console.

Usage (depuis le dossier M2_imen/) :  python src/data_validation.py
"""
from pathlib import Path

try:
    import pandas as pd
except ModuleNotFoundError as exc:
    if exc.name == "pandas":
        raise SystemExit("Dependance manquante: pandas. Installez : python -m pip install -r requirements.txt") from exc
    raise

try:
    import numpy as np
except ModuleNotFoundError as exc:
    if exc.name == "numpy":
        raise SystemExit("Dependance manquante: numpy. Installez : python -m pip install -r requirements.txt") from exc
    raise

ROOT = Path(__file__).resolve().parents[1]          # dossier M2_imen
RAW_CONSO = ROOT / "data/external/dataset_consommation_2005_03-2022_sources.xlsx"
RAW_PROD = ROOT / "data/external/production_final_INS.csv"
OUT_DIR = ROOT / "data/processed"

GROSS_FACTOR = 5.0
SUSPECT_LOW, SUSPECT_HIGH = 0.70, 1.35
PAIR_NOTE = "adjacent_flagged_months (unverified hypothesis: reporting misallocation between neighbouring months)"


def check_calendar(dates: pd.Series, name: str) -> None:
    """Verifie : pas de doublon, pas de mois manquant."""
    assert dates.is_unique, f"{name} : dates dupliquees"
    full = pd.date_range(dates.min(), dates.max(), freq="MS")
    missing = full.difference(pd.DatetimeIndex(dates))
    assert len(missing) == 0, f"{name} : mois manquants {list(missing)}"


def pair_notes(flag: np.ndarray) -> np.ndarray:
    """Note les mois imputed/suspect ayant un voisin (mois precedent ou suivant) lui aussi imputed/suspect."""
    f = pd.Series(np.asarray(flag) != "ok")
    adj = f.shift(1, fill_value=False) | f.shift(-1, fill_value=False)
    return np.where((f & adj).to_numpy(), PAIR_NOTE, "")


def has_extra_decimals(v: pd.Series) -> pd.Series:
    """Plus de 2 decimales (tolerance flottante)."""
    return (v * 100 - (v * 100).round()).abs() > 1e-6


def clean_consumption() -> pd.DataFrame:
    df = pd.read_excel(RAW_CONSO, sheet_name="Dataset").iloc[:, :3]
    if df.shape[1] == 2:
        df["source"] = ""
    df.columns = ["date", "raw", "source"]
    df["raw_row"] = df.index + 2                              # ligne dans le fichier brut (en-tete = ligne 1)
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)
    check_calendar(df["date"], "consommation")
    assert df["raw"].notna().all(), "consommation : valeurs absentes inattendues"

    # 1) detection des valeurs invalides
    year_median = df.groupby(df["date"].dt.year)["raw"].transform("median")
    invalid = (df["raw"] <= 0) | (df["raw"] > GROSS_FACTOR * year_median)
    valid = df["raw"].where(~invalid)                       # NaN si invalide
    s = pd.Series(valid.values, index=df["date"])

    # 2) remplacement par la moyenne du meme mois a n-1 et n+1
    clean = s.copy()
    for d in s.index[invalid.values]:
        prev = s.get(d - pd.DateOffset(years=1), np.nan)
        nxt = s.get(d + pd.DateOffset(years=1), np.nan)
        neighbours = [v for v in (prev, nxt) if pd.notna(v)]
        assert neighbours, f"impossible d'imputer {d:%Y-%m} : aucun voisin saisonnier valide"
        clean[d] = float(np.mean(neighbours))
        print(f"[IMPUTE] {d:%Y-%m} : {df.loc[df.date == d, 'raw'].iloc[0]:>10.2f} -> {clean[d]:.2f} GWh "
              f"(moyenne de {len(neighbours)} valeur(s) du meme mois : {', '.join(f'{v:.2f}' for v in neighbours)})")

    # 3) signalement (sans modification) des valeurs suspectes
    ratio = df["raw"] / clean.groupby(clean.index.year).transform("median").values
    suspect = (~invalid) & ((ratio < SUSPECT_LOW) | (ratio > SUSPECT_HIGH))
    for d, v, r in zip(df.loc[suspect, "date"], df.loc[suspect, "raw"], ratio[suspect]):
        print(f"[SUSPECT, conserve] {d:%Y-%m} : {v:.2f} GWh (rapport a la mediane annuelle = {r:.2f})")

    data_flag = np.where(invalid, "imputed_value", np.where(suspect, "suspect_value", "ok"))
    prov = np.where(has_extra_decimals(df["raw"]), "non_raw_precision",
                    np.where(df["source"].astype(str).str.contains("INS", na=False), "provisional_ins", "ok"))
    for y, g in df.assign(p=prov).groupby(df["date"].dt.year):
        if (g["p"] == "non_raw_precision").any():
            print(f"[PROVENANCE] {y} : {(g['p'] == 'non_raw_precision').sum()} valeur(s) avec >2 decimales (source primaire a verifier)")

    out = pd.DataFrame({"date": df["date"].dt.strftime("%Y-%m-%d"), "conso_gwh_clean": clean.values.round(2),
                        "data_flag": data_flag, "provenance_flag": prov, "data_note": pair_notes(data_flag),
                        "source": df["source"].astype(str).values, "raw_row": df["raw_row"].values})
    assert out["conso_gwh_clean"].notna().all() and (out["conso_gwh_clean"] > 0).all()
    return out


def clean_production() -> pd.DataFrame:
    df = pd.read_csv(RAW_PROD, encoding="utf-8-sig")
    df["raw_row"] = df.index + 2
    df["date"] = pd.to_datetime(df["month"] + "-01")
    df = df.sort_values("date").reset_index(drop=True)
    check_calendar(df["date"], "production")
    assert df["production_gwh"].notna().all() and (df["production_gwh"] > 0).all(), \
        "production : valeur absente ou <= 0 (non attendu, a investiguer)"
    src = df["source_bulletin"].astype(str).str.strip()
    prov = np.where(src.isin(["—", "-", "", "nan"]), "source_missing", "ok")
    flag = np.array(["ok"] * len(df))
    return pd.DataFrame({"date": df["date"].dt.strftime("%Y-%m-%d"), "production_gwh_clean": df["production_gwh"],
                         "data_flag": flag, "provenance_flag": prov, "data_note": pair_notes(flag),
                         "source": src.values, "raw_row": df["raw_row"].values})


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    conso = clean_consumption()
    prod = clean_production()
    conso.to_csv(OUT_DIR / "consommation_monthly_clean.csv", index=False)
    prod.to_csv(OUT_DIR / "production_monthly_clean.csv", index=False)
    print(f"Consommation : {len(conso)} mois ({conso.date.min()} -> {conso.date.max()})")
    print(f"Production   : {len(prod)} mois ({prod.date.min()} -> {prod.date.max()})")


if __name__ == "__main__":
    main()
