"""Fonctions et chargement communs aux scripts de la tâche C (M3 - benchmark dynamique).

Usage : définir DATA_DIR (dossier des CSV d'entrée) et OUT_DIR (dossier de sortie)
        par variables d'environnement, ou laisser les valeurs par défaut ci-dessous.
"""
python -m pip install pandas numpy statsmodels
import json, os, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")

DATA_DIR = os.environ.get("DATA_DIR", "data") + "/"
OUT_DIR = os.environ.get("OUT_DIR", "outputs") + "/"
os.makedirs(OUT_DIR, exist_ok=True)

# run_id, dataset_version, model_version : repris de m3_design.json
_design = json.load(open(DATA_DIR + "m3_design.json"))
META = dict(run_id=_design["run_id"], dataset_version=_design["dataset_version"],
            model_version=_design["model_version"])

# Annuel 2000-2025, 14 pays, format long -> tableau (pays, année) x indicateur
energy = pd.read_csv(DATA_DIR + "countries_energy.csv")
P = energy.pivot_table(index=["country", "year"], columns="indicator", values="value")
QF = energy.groupby(["country", "year"]).quality_flag.agg(
    lambda s: "provisional" if (s == "provisional").any() else "observed")
countries = sorted(energy.country.unique())
NAME = dict(pd.read_csv(DATA_DIR + "countries_reference.csv")[["country", "country_name"]].values)


def addmeta(df, status="SUCCEEDED"):
    """Ajoute les colonnes de traçabilité exigées par le contrat CSV."""
    for k, v in META.items():
        df[k] = v
    df["status"] = status
    return df
