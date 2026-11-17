"""
Consommation électrique mensuelle - Tunisie (GWh)
Seuil  = moyenne du même mois sur les années voisines (fenêtre glissante centrée)
Résidu = Consommation - Seuil
Puis Z-score robuste (médiane / MAD) sur le résidu + visualisations.

Usage : python main.py                    (cherche un .xlsx dans data/)
        python main.py chemin/fichier.xlsx
"""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ----------------------------------------------------------------------------
# 0. PARAMÈTRES
# ----------------------------------------------------------------------------
FEUILLE = "Dataset"
NB_ANNEES = 5          # nombre d'années utilisées pour la moyenne (centrée : 2 avant + année + 2 après)
MIN_ANNEES = 3         # minimum d'années requis (utile pour les premières / dernières années)
INCLURE_LA_VALEUR = True   # True : la valeur du mois entre dans sa propre moyenne
                           # False : moyenne des années voisines uniquement (plus sensible aux anomalies)
SEUIL_Z = 3.5          # seuil du Z-score robuste

BASE = Path(__file__).resolve().parent
# Cherche automatiquement un fichier .xlsx dans data/ (ou à côté de main.py), quel que soit son nom
candidats = sorted(list((BASE / "data").glob("*.xlsx")) + list(BASE.glob("*.xlsx")))
candidats = [p for p in candidats if not p.name.startswith("~$")]   # ignore les fichiers temporaires Excel
FICHIER = candidats[0] if candidats else None
if len(sys.argv) > 1:                       # ou: python main.py chemin/fichier.xlsx
    FICHIER = Path(sys.argv[1])
if FICHIER is None:
    sys.exit("Aucun fichier .xlsx trouvé : mettez votre fichier dans le dossier data/.")
print(f"Fichier utilisé : {FICHIER}")

SORTIE = BASE / "resultats"
SORTIE.mkdir(exist_ok=True)

plt.rcParams.update({"figure.dpi": 110, "axes.grid": True, "grid.alpha": 0.3,
                     "axes.spines.top": False, "axes.spines.right": False})

# ----------------------------------------------------------------------------
# 1. CHARGEMENT DE LA DATA
# ----------------------------------------------------------------------------
df = pd.read_excel(FICHIER, sheet_name=FEUILLE).iloc[:, :2]
df.columns = ["Date", "Conso"]
df["Date"] = pd.to_datetime(df["Date"])
df = df.sort_values("Date").reset_index(drop=True)
df["Annee"] = df["Date"].dt.year
df["Mois"] = df["Date"].dt.month
print(f"{len(df)} observations de {df['Date'].min():%m/%Y} à {df['Date'].max():%m/%Y}")

# ----------------------------------------------------------------------------
# 2. COLONNE SEUIL : moyenne du même mois sur les années voisines
#    (ex. pour mars 2010 : moyenne des mars 2008, 2009, 2010, 2011, 2012)
# ----------------------------------------------------------------------------
def moyenne_voisine(s):
    r = s.rolling(NB_ANNEES, center=True, min_periods=MIN_ANNEES)
    somme, nb = r.sum(), r.count()
    if INCLURE_LA_VALEUR:
        return somme / nb
    return (somme - s) / (nb - 1)                 # sans la valeur elle-même

df["Seuil"] = df.groupby("Mois")["Conso"].transform(moyenne_voisine)

# ----------------------------------------------------------------------------
# 3. COLONNE RÉSIDU = Conso - Seuil
# ----------------------------------------------------------------------------
df["Residu"] = df["Conso"] - df["Seuil"]

# ----------------------------------------------------------------------------
# 4. Z-SCORE ROBUSTE SUR LE RÉSIDU :  Z = 0.6745 * (r - médiane) / MAD
# ----------------------------------------------------------------------------
med_r = df["Residu"].median()
mad_r = (df["Residu"] - med_r).abs().median()
df["Z_robuste"] = 0.6745 * (df["Residu"] - med_r) / mad_r
df["Anomalie"] = df["Z_robuste"].abs() > SEUIL_Z

borne = SEUIL_Z * mad_r / 0.6745
print(f"\nRésidu : médiane = {med_r:.2f} | MAD = {mad_r:.2f} | bornes = [{med_r - borne:.1f} ; {med_r + borne:.1f}] GWh")
print(f"\n=== Anomalies (|Z| > {SEUIL_Z}) : {df['Anomalie'].sum()} ===")
if df["Anomalie"].any():
    print(df.loc[df["Anomalie"], ["Date", "Conso", "Seuil", "Residu", "Z_robuste"]].to_string(index=False, float_format="%.2f"))

# Vérification : toutes les lignes doivent avoir un Seuil et un Résidu
print(f"\nLignes avec Seuil calculé : {df['Seuil'].notna().sum()} / {len(df)}")

print("\n=== Dataset complet (toutes les lignes) ===")
print(df.to_string(index=False, float_format="%.2f"))

# ----------------------------------------------------------------------------
# 5. VISUALISATIONS
# ----------------------------------------------------------------------------
# Fig 1 : consommation vs seuil
fig, ax = plt.subplots(figsize=(13, 5))
ax.plot(df["Date"], df["Conso"], color="#4c72b0", lw=1.3, label="Consommation")
ax.plot(df["Date"], df["Seuil"], color="#dd8452", lw=1.8, label="Seuil (moyenne du mois, années voisines)")
ax.scatter(df.loc[df["Anomalie"], "Date"], df.loc[df["Anomalie"], "Conso"],
           color="red", s=50, zorder=5, label="Anomalie")
ax.set_ylabel("GWh")
ax.set_title("Consommation mensuelle et seuil")
ax.legend(loc="upper left")
plt.tight_layout()
plt.savefig(SORTIE / "01_conso_vs_seuil.png")

# Fig 2 : résidu avec bornes
fig, ax = plt.subplots(figsize=(13, 5))
ax.plot(df["Date"], df["Residu"], color="#4c72b0", lw=1.2)
ax.axhline(0, color="k", lw=0.8)
ax.axhline(med_r + borne, color="red", ls=":", label=f"Bornes Z = ±{SEUIL_Z}")
ax.axhline(med_r - borne, color="red", ls=":")
ax.scatter(df.loc[df["Anomalie"], "Date"], df.loc[df["Anomalie"], "Residu"],
           color="red", s=50, zorder=5, label="Anomalie")
ax.set_ylabel("GWh")
ax.set_title("Résidu = Consommation - Seuil")
ax.legend()
plt.tight_layout()
plt.savefig(SORTIE / "02_residu.png")

# Fig 3 : Z-score robuste du résidu
fig, ax = plt.subplots(figsize=(13, 4))
ax.bar(df["Date"], df["Z_robuste"], width=25,
       color=np.where(df["Anomalie"], "red", "#4c72b0"))
ax.axhline(SEUIL_Z, color="k", ls="--", lw=1)
ax.axhline(-SEUIL_Z, color="k", ls="--", lw=1)
ax.set_title("Z-score robuste du résidu")
plt.tight_layout()
plt.savefig(SORTIE / "03_zscore_residu.png")

# Fig 4 : histogramme + boxplot du résidu
fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
axes[0].hist(df["Residu"], bins=35, color="#4c72b0", edgecolor="white")
axes[0].axvline(med_r, color="k", ls="--", label="Médiane")
axes[0].axvline(med_r - borne, color="red", ls=":", label=f"Bornes Z = ±{SEUIL_Z}")
axes[0].axvline(med_r + borne, color="red", ls=":")
axes[0].set_title("Distribution du résidu")
axes[0].set_xlabel("GWh")
axes[0].legend()
axes[1].boxplot([df.loc[df["Mois"] == m, "Residu"].dropna() for m in range(1, 13)],
                tick_labels=["Jan", "Fév", "Mar", "Avr", "Mai", "Juin",
                             "Juil", "Août", "Sep", "Oct", "Nov", "Déc"])
axes[1].set_title("Résidu par mois")
plt.tight_layout()
plt.savefig(SORTIE / "04_distribution_residu.png")

# Fig 5 : heatmap du résidu (année x mois)
pivot = df.pivot(index="Annee", columns="Mois", values="Residu")
lim = np.nanpercentile(np.abs(pivot.values), 95)
fig, ax = plt.subplots(figsize=(11, 6))
im = ax.imshow(pivot.values, aspect="auto", cmap="RdBu_r", vmin=-lim, vmax=lim)
ax.set_xticks(range(12)); ax.set_xticklabels(range(1, 13))
ax.set_yticks(range(len(pivot))); ax.set_yticklabels(pivot.index)
ax.set_xlabel("Mois"); ax.set_ylabel("Année"); ax.grid(False)
ax.set_title("Résidu (GWh) – année x mois")
plt.colorbar(im, ax=ax, label="GWh")
plt.tight_layout()
plt.savefig(SORTIE / "05_heatmap_residu.png")

# ----------------------------------------------------------------------------
# 6. EXPORT
# ----------------------------------------------------------------------------
df.to_excel(SORTIE / "Dataset_residu.xlsx", index=False)
print(f"\nRésultats enregistrés dans : {SORTIE}")
plt.show()