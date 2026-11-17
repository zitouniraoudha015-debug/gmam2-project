"""
Production électrique mensuelle - Tunisie (GWh)
Seuil  = moyenne du même mois sur les années voisines (fenêtre glissante centrée)
Résidu = Production - Seuil
Z-score robuste (médiane / MAD) sur le résidu.

Sortie : UN SEUL fichier PDF (resultats/Rapport_figures.pdf) contenant toutes les figures,
avec une description sous chaque figure, + le dataset complet en Excel.

Usage : python main.py                    (cherche un .csv ou .xlsx dans data/)
        python main.py chemin/fichier.csv
"""
from pathlib import Path
import sys
import textwrap

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

# ----------------------------------------------------------------------------
# 0. PARAMÈTRES
# ----------------------------------------------------------------------------
FEUILLE = "Dataset"    # utilisé seulement si le fichier est un Excel
NB_ANNEES = 5          # nombre d'années utilisées pour la moyenne (centrée : 2 avant + année + 2 après)
MIN_ANNEES = 3         # minimum d'années requis (premières / dernières années de la série)
INCLURE_LA_VALEUR = True   # True : la valeur du mois entre dans sa propre moyenne
                           # False : moyenne des années voisines uniquement
SEUIL_Z = 3.5          # seuil du Z-score robuste (Iglewicz & Hoaglin)

BASE = Path(__file__).resolve().parent
candidats = sorted([p for dossier in [BASE / "data", BASE] for ext in ("*.csv", "*.xlsx")
                    for p in dossier.glob(ext)])
candidats = [p for p in candidats if not p.name.startswith("~$")]   # ignore les fichiers temporaires Excel
FICHIER = candidats[0] if candidats else None
if len(sys.argv) > 1:
    FICHIER = Path(sys.argv[1])
if FICHIER is None:
    sys.exit("Aucun fichier .csv / .xlsx trouvé : mettez votre fichier dans le dossier data/.")
print(f"Fichier utilisé : {FICHIER}")

SORTIE = BASE / "resultats"
SORTIE.mkdir(exist_ok=True)

plt.rcParams.update({"figure.dpi": 110, "axes.grid": True, "grid.alpha": 0.3,
                     "axes.spines.top": False, "axes.spines.right": False})
FORMAT_PAGE = (11.69, 8.27)     # A4 paysage (pouces)
MOIS = ["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"]

# ----------------------------------------------------------------------------
# 1. CHARGEMENT DE LA DATA
# ----------------------------------------------------------------------------
if FICHIER.suffix.lower() == ".csv":
    brut = pd.read_csv(FICHIER, sep=None, engine="python", encoding="utf-8-sig")   # séparateur détecté (; , tab)
else:
    brut = pd.read_excel(FICHIER, sheet_name=FEUILLE)
col_date = "month" if "month" in brut.columns else brut.columns[0]
col_val = "production_gwh" if "production_gwh" in brut.columns else brut.columns[1]
df = brut[[col_date, col_val]].copy()
df.columns = ["Date", "Production"]
df["Date"] = pd.to_datetime(df["Date"].astype(str).str.strip())          # ex. 2007-10 -> 01/10/2007
df["Production"] = pd.to_numeric(df["Production"].astype(str).str.replace(",", "."), errors="coerce")
df = df.dropna().sort_values("Date").reset_index(drop=True)
mois_manquants = pd.date_range(df["Date"].min(), df["Date"].max(), freq="MS").difference(df["Date"])
if len(mois_manquants):
    print(f"ATTENTION : {len(mois_manquants)} mois manquants : {[f'{d:%m/%Y}' for d in mois_manquants]}")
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
    return (somme - s) / (nb - 1)

df["Seuil"] = df.groupby("Mois")["Production"].transform(moyenne_voisine)

# ----------------------------------------------------------------------------
# 3. COLONNE RÉSIDU = Production - Seuil
# ----------------------------------------------------------------------------
df["Residu"] = df["Production"] - df["Seuil"]

# ----------------------------------------------------------------------------
# 4. Z-SCORE ROBUSTE SUR LE RÉSIDU :  Z = 0.6745 * (r - médiane) / MAD
# ----------------------------------------------------------------------------
med_r = df["Residu"].median()
mad_r = (df["Residu"] - med_r).abs().median()
df["Z_robuste"] = 0.6745 * (df["Residu"] - med_r) / mad_r
df["Anomalie"] = df["Z_robuste"].abs() > SEUIL_Z

borne = SEUIL_Z * mad_r / 0.6745
b_inf, b_sup = med_r - borne, med_r + borne
n_anom = int(df["Anomalie"].sum())
anom = df[df["Anomalie"]].copy()

print(f"\nRésidu : médiane = {med_r:.2f} | MAD = {mad_r:.2f} | bornes = [{b_inf:.1f} ; {b_sup:.1f}] GWh")
print(f"Lignes avec Seuil calculé : {df['Seuil'].notna().sum()} / {len(df)}")
print(f"\n=== Anomalies (|Z| > {SEUIL_Z}) : {n_anom} ===")
if n_anom:
    print(anom[["Date", "Production", "Seuil", "Residu", "Z_robuste"]].to_string(index=False, float_format="%.2f"))
print("\n=== Dataset complet (toutes les lignes) ===")
print(df.to_string(index=False, float_format="%.2f"))

# ----------------------------------------------------------------------------
# 5. OUTILS POUR LE RAPPORT PDF (figure + description dessous)
# ----------------------------------------------------------------------------
def ajouter_description(fig, titre, texte, largeur=125):
    """Ajoute 'titre' + 'texte' sous la figure (le haut de la page reste pour le graphique)."""
    fig.tight_layout(rect=[0.02, 0.24, 0.98, 0.97])
    corps = "\n".join(textwrap.fill(p, largeur) for p in texte.split("\n"))
    fig.text(0.04, 0.205, titre, fontsize=11, fontweight="bold", va="top")
    fig.text(0.04, 0.17, corps, fontsize=9.5, va="top", linespacing=1.4)


def liste_anomalies(n_max=6):
    """Texte court : les anomalies les plus fortes."""
    if not n_anom:
        return "aucune anomalie"
    top = anom.reindex(anom["Z_robuste"].abs().sort_values(ascending=False).index).head(n_max)
    return ", ".join(f"{d:%m/%Y} (Z = {z:+.1f})" for d, z in zip(top["Date"], top["Z_robuste"]))


figures = []

# --- Page de garde : résumé ---
fig = plt.figure(figsize=FORMAT_PAGE)
fig.text(0.5, 0.92, "Détection d'anomalies par Z-score robuste sur le résidu", ha="center",
         fontsize=18, fontweight="bold")
fig.text(0.5, 0.87, "Production mensuelle d'électricité - Tunisie (GWh)", ha="center", fontsize=13)
resume = (
    f"Données : {len(df)} mois, de {df['Date'].min():%m/%Y} à {df['Date'].max():%m/%Y}.\n\n"
    f"1) Seuil = moyenne du même mois sur {NB_ANNEES} années voisines (centrées, minimum {MIN_ANNEES} années).\n"
    f"2) Résidu = Production - Seuil.\n"
    f"3) Z robuste = 0.6745 x (Résidu - médiane des résidus) / MAD, avec MAD = médiane(|Résidu - médiane|).\n"
    f"4) Un mois est une anomalie si |Z| > {SEUIL_Z}.\n\n"
    f"Médiane des résidus = {med_r:.2f} GWh ; MAD = {mad_r:.2f} GWh ; "
    f"bornes normales du résidu = [{b_inf:.1f} ; {b_sup:.1f}] GWh.\n\n"
    f"Nombre d'anomalies détectées : {n_anom} sur {len(df)} mois.\n"
    f"Les plus fortes : {liste_anomalies()}."
)
corps = "\n".join(textwrap.fill(p, 110) if p else "" for p in resume.split("\n"))
fig.text(0.07, 0.78, corps, fontsize=11.5, va="top", linespacing=1.5)
figures.append(fig)

# --- Figure 1 : production vs seuil ---
fig, ax = plt.subplots(figsize=FORMAT_PAGE)
ax.plot(df["Date"], df["Production"], color="#4c72b0", lw=1.3, label="Production")
ax.plot(df["Date"], df["Seuil"], color="#dd8452", lw=1.8, label="Seuil (moyenne du mois, années voisines)")
ax.scatter(anom["Date"], anom["Production"], color="red", s=50, zorder=5, label="Anomalie")
ax.set_ylabel("GWh")
ax.set_title("Figure 1 - Production mensuelle et seuil")
ax.legend(loc="upper left")
ajouter_description(
    fig, "Figure 1 - Production mensuelle et seuil",
    "La courbe bleue est la production mensuelle d'électricité (GWh). La courbe orange est le seuil : "
    f"pour chaque mois, la moyenne de la production du même mois sur {NB_ANNEES} années voisines. "
    f"Elle suit la tendance à la hausse et la saisonnalité. Les points rouges sont les {n_anom} mois dont la "
    "production s'écarte fortement de ce seuil. L'écart vertical entre les deux courbes est le résidu.")
figures.append(fig)

# --- Figure 2 : résidu avec bornes ---
fig, ax = plt.subplots(figsize=FORMAT_PAGE)
ax.plot(df["Date"], df["Residu"], color="#4c72b0", lw=1.2)
ax.axhline(0, color="k", lw=0.8)
ax.axhline(b_sup, color="red", ls=":", label=f"Bornes Z = ±{SEUIL_Z}")
ax.axhline(b_inf, color="red", ls=":")
ax.scatter(anom["Date"], anom["Residu"], color="red", s=50, zorder=5, label="Anomalie")
ax.set_ylabel("GWh")
ax.set_title("Figure 2 - Résidu = Production - Seuil")
ax.legend()
ajouter_description(
    fig, "Figure 2 - Résidu et bornes de détection",
    "Le résidu est l'écart entre la production réelle et le seuil ; il est centré autour de 0 car la tendance "
    f"et la saisonnalité ont été retirées. Les lignes pointillées rouges sont les bornes correspondant à |Z| = {SEUIL_Z}, "
    f"soit [{b_inf:.0f} ; {b_sup:.0f}] GWh. Tout point hors de ces bornes (en rouge) est une anomalie : "
    "un résidu positif indique une production anormalement haute pour ce mois, un résidu négatif une production anormalement basse.")
figures.append(fig)

# --- Figure 3 : Z-score robuste ---
fig, ax = plt.subplots(figsize=FORMAT_PAGE)
ax.bar(df["Date"], df["Z_robuste"], width=25, color=np.where(df["Anomalie"], "red", "#4c72b0"))
ax.axhline(SEUIL_Z, color="k", ls="--", lw=1)
ax.axhline(-SEUIL_Z, color="k", ls="--", lw=1)
ax.set_ylabel("Z robuste")
ax.set_title("Figure 3 - Z-score robuste du résidu")
ajouter_description(
    fig, "Figure 3 - Z-score robuste du résidu",
    "Chaque barre est le Z robuste d'un mois : Z = 0.6745 x (résidu - médiane) / MAD. Il mesure l'éloignement du résidu "
    f"par rapport à la variabilité habituelle, sans être faussé par les valeurs extrêmes (médiane et MAD au lieu de moyenne et écart-type). "
    f"Les traits pointillés marquent le seuil de ±{SEUIL_Z} ; les barres rouges le dépassent. "
    f"Anomalies les plus fortes : {liste_anomalies()}.")
figures.append(fig)

# --- Figure 4 : histogramme + résidu par mois ---
fig, axes = plt.subplots(1, 2, figsize=FORMAT_PAGE)
axes[0].hist(df["Residu"], bins=35, color="#4c72b0", edgecolor="white")
axes[0].axvline(med_r, color="k", ls="--", label="Médiane")
axes[0].axvline(b_inf, color="red", ls=":", label=f"Bornes Z = ±{SEUIL_Z}")
axes[0].axvline(b_sup, color="red", ls=":")
axes[0].set_title("Distribution du résidu")
axes[0].set_xlabel("GWh")
axes[0].legend()
axes[1].boxplot([df.loc[df["Mois"] == m, "Residu"].dropna() for m in range(1, 13)])
axes[1].set_xticklabels(MOIS, fontsize=8)
axes[1].set_title("Résidu par mois")
axes[1].set_ylabel("GWh")
ajouter_description(
    fig, "Figure 4 - Distribution du résidu et répartition par mois",
    "À gauche : histogramme des résidus. La grande majorité est regroupée autour de 0 (médiane en pointillé noir), "
    "et les valeurs au-delà des bornes rouges sont les anomalies. "
    "À droite : un boxplot du résidu pour chaque mois de l'année. Il permet de vérifier que le résidu est comparable d'un mois à l'autre "
    "et de repérer les mois où les écarts sont les plus fréquents ; les points isolés au-dessus ou en dessous des boîtes sont les valeurs atypiques.")
figures.append(fig)

# --- Figure 5 : heatmap du résidu ---
pivot = df.pivot(index="Annee", columns="Mois", values="Residu")
lim = np.nanpercentile(np.abs(pivot.values), 95)
fig, ax = plt.subplots(figsize=FORMAT_PAGE)
im = ax.imshow(pivot.values, aspect="auto", cmap="RdBu_r", vmin=-lim, vmax=lim)
ax.set_xticks(range(12)); ax.set_xticklabels(range(1, 13))
ax.set_yticks(range(len(pivot))); ax.set_yticklabels(pivot.index)
ax.set_xlabel("Mois"); ax.set_ylabel("Année"); ax.grid(False)
ax.set_title("Figure 5 - Résidu (GWh) par année et par mois")
plt.colorbar(im, ax=ax, label="GWh")
ajouter_description(
    fig, "Figure 5 - Carte de chaleur du résidu (année x mois)",
    "Chaque case correspond à un mois : en ligne l'année, en colonne le mois. La couleur représente le résidu : rouge quand la production "
    "est au-dessus du seuil, bleu quand elle est en dessous, blanc quand elle est proche de la normale. L'échelle est limitée au 95e percentile "
    "des écarts absolus pour que les cas extrêmes ressortent. Les cases très foncées correspondent aux anomalies ; deux cases foncées de couleurs "
    "opposées sur des mois consécutifs peuvent indiquer un décalage de comptabilisation d'un mois à l'autre.")
figures.append(fig)

# ----------------------------------------------------------------------------
# 6. EXPORT : un seul PDF + Excel
# ----------------------------------------------------------------------------
with PdfPages(SORTIE / "Rapport_figures.pdf") as pdf:
    for f in figures:
        pdf.savefig(f)

df.to_excel(SORTIE / "Dataset_residu.xlsx", index=False)
print(f"\nRapport PDF : {SORTIE / 'Rapport_figures.pdf'}")
print(f"Dataset avec Seuil / Résidu / Z : {SORTIE / 'Dataset_residu.xlsx'}")
plt.show()