"""
Écart (faille) entre PRODUCTION et CONSOMMATION d'électricité - Tunisie (GWh)
Calcul et modélisation sur les mêmes dates (mois communs aux deux séries).

    Écart = Production - Consommation            Taux d'écart = Écart / Production (en %)

Modélisation : régression robuste de Huber de l'écart (variables : Production, tendance, saisonnalité),
comparaison de 4 modèles (erreur dans l'échantillon + erreur hors échantillon sur les derniers mois),
puis détection des mois où l'écart est anormal (Z-score robuste sur le résidu du modèle).

Sortie : resultats/Rapport_ecart.pdf (toutes les figures + description sous chaque figure)
         resultats/Ecart_conso_prod.xlsx (dataset complet, comparaison des modèles, coefficients)

Usage : python main.py                       (cherche les fichiers dans data/ : nom contenant
                                              "consommation" et "production")
        python main.py conso.xlsx prod.csv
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
HOLDOUT = 24        # nombre de derniers mois gardés pour tester les modèles (hors échantillon)
SEUIL_Z = 3.5       # seuil du Z-score robuste pour détecter les mois anormaux
K_HUBER = 1.345     # constante de la régression de Huber (valeur standard)

BASE = Path(__file__).resolve().parent
SORTIE = BASE / "resultats"
SORTIE.mkdir(exist_ok=True)

plt.rcParams.update({"figure.dpi": 110, "axes.grid": True, "grid.alpha": 0.3,
                     "axes.spines.top": False, "axes.spines.right": False})
FORMAT_PAGE = (11.69, 8.27)     # A4 paysage
MOIS = ["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"]


# ----------------------------------------------------------------------------
# 1. CHARGEMENT DES DEUX SÉRIES
# ----------------------------------------------------------------------------
def trouver(mot):
    """Cherche dans data/ (ou à côté de main.py) un .xlsx/.csv dont le nom contient 'mot'."""
    cand = sorted(p for dossier in [BASE / "data", BASE] if dossier.exists()
                  for ext in ("*.xlsx", "*.csv") for p in dossier.glob(ext)
                  if mot in p.name.lower() and not p.name.startswith("~$"))
    return cand[0] if cand else None


def lire_serie(chemin, nom):
    """Lit un fichier (2 premières colonnes : date, valeur) -> DataFrame [Date, nom]."""
    if chemin.suffix.lower() == ".csv":
        brut = pd.read_csv(chemin, sep=None, engine="python", encoding="utf-8-sig")
    else:
        feuilles = pd.ExcelFile(chemin).sheet_names
        brut = pd.read_excel(chemin, sheet_name="Dataset" if "Dataset" in feuilles else feuilles[0])
    s = brut.iloc[:, :2].copy()
    s.columns = ["Date", nom]
    s["Date"] = pd.to_datetime(s["Date"].astype(str).str.strip()).dt.to_period("M").dt.to_timestamp()
    s[nom] = pd.to_numeric(s[nom].astype(str).str.replace(",", "."), errors="coerce")
    return s.dropna().drop_duplicates("Date").sort_values("Date").reset_index(drop=True)


f_conso = Path(sys.argv[1]) if len(sys.argv) > 2 else trouver("consommation")
f_prod = Path(sys.argv[2]) if len(sys.argv) > 2 else trouver("production")
if f_conso is None or f_prod is None:
    sys.exit("Fichiers introuvables : mettez dans data/ un fichier dont le nom contient 'consommation' "
             "et un autre dont le nom contient 'production'.")
print(f"Consommation : {f_conso}\nProduction   : {f_prod}")

conso = lire_serie(f_conso, "Consommation")
prod = lire_serie(f_prod, "Production")
print(f"Consommation : {len(conso)} mois ({conso['Date'].min():%m/%Y} - {conso['Date'].max():%m/%Y})")
print(f"Production   : {len(prod)} mois ({prod['Date'].min():%m/%Y} - {prod['Date'].max():%m/%Y})")

# mêmes dates uniquement
df = conso.merge(prod, on="Date", how="inner").sort_values("Date").reset_index(drop=True)
n = len(df)
print(f"\nMois communs : {n} ({df['Date'].min():%m/%Y} - {df['Date'].max():%m/%Y})")
manquants = pd.date_range(df["Date"].min(), df["Date"].max(), freq="MS").difference(df["Date"])
if len(manquants):
    print(f"ATTENTION : {len(manquants)} mois absents d'une des séries : {[f'{d:%m/%Y}' for d in manquants]}")
for col in ["Consommation", "Production"]:
    nb0 = int((df[col] <= 0).sum())
    if nb0:
        print(f"ATTENTION : {nb0} valeur(s) nulle(s) ou négative(s) dans {col} : "
              f"{[f'{d:%m/%Y}' for d in df.loc[df[col] <= 0, 'Date']]} -> corrigez-les avant la modélisation.")

df["Annee"] = df["Date"].dt.year
df["Mois"] = df["Date"].dt.month

# ----------------------------------------------------------------------------
# 2. CALCUL DE L'ÉCART
# ----------------------------------------------------------------------------
df["Ecart"] = df["Production"] - df["Consommation"]                     # GWh
df["Taux_ecart_pct"] = df["Ecart"] / df["Production"] * 100             # % de la production
df["Ecart_moy12"] = df["Ecart"].rolling(12, center=True, min_periods=6).mean()
df["Taux_moy12"] = df["Taux_ecart_pct"].rolling(12, center=True, min_periods=6).mean()

part_prod_sup = (df["Ecart"] > 0).mean() * 100
ecart_moy, ecart_med = df["Ecart"].mean(), df["Ecart"].median()
taux_med = df["Taux_ecart_pct"].median()
corr = df["Consommation"].corr(df["Production"])
med_mois = df.groupby("Mois")[["Consommation", "Production"]].median()
amp = (med_mois.max() - med_mois.min()) / med_mois.mean() * 100      # amplitude saisonnière en % de la moyenne
print(f"\nÉcart moyen = {ecart_moy:.1f} GWh | médian = {ecart_med:.1f} GWh | taux médian = {taux_med:.1f} % de la production")
print(f"Production > Consommation dans {part_prod_sup:.0f} % des mois | corrélation = {corr:.2f}")

par_annee = df.groupby("Annee").agg(Nb_mois=("Ecart", "size"), Ecart_moyen=("Ecart", "mean"),
                                    Taux_moyen_pct=("Taux_ecart_pct", "mean")).round(1)
print("\n=== Écart par année ===")
print(par_annee.to_string())


# ----------------------------------------------------------------------------
# 3. MODÉLISATION DE L'ÉCART (régression robuste de Huber)
# ----------------------------------------------------------------------------
def huber(X, y, k=K_HUBER, iters=100):
    """Régression de Huber (moindres carrés repondérés) : peu sensible aux mois aberrants."""
    w = np.ones(len(y))
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        sw = np.sqrt(w)
        b = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]
        r = y - X @ b
        s = np.median(np.abs(r - np.median(r))) / 0.6745
        if s == 0:
            break
        u = np.abs(r) / (k * s)
        w_new = np.where(u <= 1, 1.0, 1.0 / u)
        if np.allclose(w, w_new, atol=1e-8):
            break
        w = w_new
    return b


t = np.arange(n) / 12.0                                            # temps en années
saison = np.column_stack([(df["Mois"] == m).astype(float).values for m in range(2, 13)])
noms_mois = [f"Mois_{m}" for m in range(2, 13)]                    # janvier = référence
un = np.ones(n)
P = df["Production"].values

SPECS = {
    "M1 Production": (["Constante", "Production"], np.column_stack([un, P])),
    "M2 Tendance + saison": (["Constante", "Tendance (par an)"] + noms_mois, np.column_stack([un, t, saison])),
    "M3 Production + saison": (["Constante", "Production"] + noms_mois, np.column_stack([un, P, saison])),
    "M4 Production + tendance + saison": (["Constante", "Production", "Tendance (par an)"] + noms_mois,
                                          np.column_stack([un, P, t, saison])),
}

y = df["Ecart"].values
H = min(HOLDOUT, n // 4)
train = np.arange(n) < n - H
lignes, details = [], {}
for nom, (vars_, X) in SPECS.items():
    b = huber(X, y)
    fit = X @ b
    res = y - fit
    r2 = 1 - (res ** 2).sum() / ((y - y.mean()) ** 2).sum()
    b_tr = huber(X[train], y[train])
    pred_test = X[~train] @ b_tr
    err_test = y[~train] - pred_test
    lignes.append({"Modèle": nom, "Nb_variables": X.shape[1], "R2": r2,
                   "MAE_echantillon": np.abs(res).mean(), "MAE_hors_echantillon": np.abs(err_test).mean(),
                   "Erreur_mediane_hors_ech": np.median(np.abs(err_test))})
    details[nom] = {"vars": vars_, "b": b, "fit": fit, "pred_test": pred_test}

comparaison = pd.DataFrame(lignes)
meilleur = comparaison.loc[comparaison["MAE_hors_echantillon"].idxmin(), "Modèle"]
print(f"\n=== Comparaison des modèles (derniers {H} mois = hors échantillon) ===")
print(comparaison.to_string(index=False, float_format="%.2f"))
print(f"\nMeilleur modèle (plus faible erreur hors échantillon) : {meilleur}")

best = details[meilleur]
coef = pd.DataFrame({"Variable": best["vars"], "Coefficient": best["b"]})
print("\n=== Coefficients du meilleur modèle ===")
print(coef.to_string(index=False, float_format="%.3f"))

df["Ecart_modele"] = best["fit"]
df["Residu_modele"] = df["Ecart"] - df["Ecart_modele"]
df["Conso_estimee"] = df["Production"] - df["Ecart_modele"]       # consommation reconstituée par le modèle

# Z-score robuste sur le résidu du modèle
med_r = df["Residu_modele"].median()
mad_r = (df["Residu_modele"] - med_r).abs().median()
df["Z_robuste"] = 0.6745 * (df["Residu_modele"] - med_r) / mad_r
df["Anomalie"] = df["Z_robuste"].abs() > SEUIL_Z
anom = df[df["Anomalie"]].copy()
borne = SEUIL_Z * mad_r / 0.6745
b_inf, b_sup = med_r - borne, med_r + borne

# paires de mois consécutifs d'anomalies de signes opposés (décalage de comptabilisation probable)
paires = []
idx = list(anom.index)
for i, j in zip(idx[:-1], idx[1:]):
    if j == i + 1 and np.sign(df.loc[i, "Residu_modele"]) != np.sign(df.loc[j, "Residu_modele"]):
        paires.append(f"{df.loc[i, 'Date']:%m/%Y}-{df.loc[j, 'Date']:%m/%Y}")

print(f"\n=== Mois où l'écart est anormal (|Z| > {SEUIL_Z}) : {len(anom)} ===")
if len(anom):
    print(anom[["Date", "Consommation", "Production", "Ecart", "Ecart_modele", "Residu_modele", "Z_robuste"]]
          .to_string(index=False, float_format="%.1f"))
if paires:
    print(f"Paires consécutives de signes opposés : {', '.join(paires)}")

mae_best = comparaison.set_index("Modèle").loc[meilleur, "MAE_hors_echantillon"]
r2_best = comparaison.set_index("Modèle").loc[meilleur, "R2"]
coef_prod = coef.set_index("Variable")["Coefficient"].get("Production", None)
coef_t = coef.set_index("Variable")["Coefficient"].get("Tendance (par an)", None)

# ----------------------------------------------------------------------------
# 4. RAPPORT PDF (figures + description sous chaque figure)
# ----------------------------------------------------------------------------
def ajouter_description(fig, titre, texte, largeur=125):
    fig.tight_layout(rect=[0.02, 0.24, 0.98, 0.97])
    corps = "\n".join(textwrap.fill(p, largeur) for p in texte.split("\n"))
    fig.text(0.04, 0.205, titre, fontsize=11, fontweight="bold", va="top")
    fig.text(0.04, 0.17, corps, fontsize=9.5, va="top", linespacing=1.4)


def liste_anomalies(n_max=6):
    if not len(anom):
        return "aucune"
    top = anom.reindex(anom["Z_robuste"].abs().sort_values(ascending=False).index).head(n_max)
    return ", ".join(f"{d:%m/%Y} (Z = {z:+.1f})" for d, z in zip(top["Date"], top["Z_robuste"]))


figures = []

# --- Page de garde ---
fig = plt.figure(figsize=FORMAT_PAGE)
fig.text(0.5, 0.93, "Écart entre production et consommation d'électricité", ha="center", fontsize=18, fontweight="bold")
fig.text(0.5, 0.885, "Tunisie - mêmes dates - GWh", ha="center", fontsize=13)
lignes_txt = [
    f"Période commune : {df['Date'].min():%m/%Y} - {df['Date'].max():%m/%Y} ({n} mois).",
    "",
    "Écart = Production - Consommation ; Taux d'écart = Écart / Production x 100.",
    f"Écart moyen = {ecart_moy:.0f} GWh, médian = {ecart_med:.0f} GWh ; taux médian = {taux_med:.1f} % de la production. "
    f"La production dépasse la consommation dans {part_prod_sup:.0f} % des mois (corrélation des deux séries = {corr:.2f}).",
    "",
    f"Modélisation : régression robuste de Huber de l'écart, 4 modèles comparés sur les {H} derniers mois (hors échantillon).",
    f"Meilleur modèle : {meilleur} (R2 = {r2_best:.2f} ; erreur absolue moyenne hors échantillon = {mae_best:.0f} GWh).",
]
if coef_prod is not None:
    lignes_txt.append(f"Effet de la production : +1 GWh produit s'accompagne de {coef_prod:+.2f} GWh d'écart, "
                      f"les autres variables du modèle étant fixées.")
if coef_t is not None:
    lignes_txt.append(f"Tendance de l'écart, à production et saison données : {coef_t:+.1f} GWh par an.")
lignes_txt += ["", f"Mois où l'écart est anormal (|Z robuste| > {SEUIL_Z}) : {len(anom)}. Les plus forts : {liste_anomalies()}."]
if paires:
    lignes_txt.append(f"Paires de mois consécutifs d'anomalies de signes opposés : {', '.join(paires)} "
                      "(compatibles avec un décalage de comptabilisation d'un mois à l'autre).")
corps = "\n".join(textwrap.fill(p, 115) if p else "" for p in lignes_txt)
fig.text(0.07, 0.80, corps, fontsize=11, va="top", linespacing=1.5)
figures.append(fig)

# --- Figure 1 : consommation et production ---
fig, ax = plt.subplots(figsize=FORMAT_PAGE)
ax.plot(df["Date"], df["Production"], color="#4c72b0", lw=1.4, label="Production")
ax.plot(df["Date"], df["Consommation"], color="#dd8452", lw=1.4, label="Consommation")
ax.fill_between(df["Date"], df["Consommation"], df["Production"], where=df["Production"] >= df["Consommation"],
                color="#4c72b0", alpha=0.18, interpolate=True, label="Écart (production > consommation)")
ax.fill_between(df["Date"], df["Consommation"], df["Production"], where=df["Production"] < df["Consommation"],
                color="red", alpha=0.25, interpolate=True, label="Écart négatif (consommation > production)")
ax.set_ylabel("GWh")
ax.set_title("Figure 1 - Production et consommation mensuelles")
ax.legend(loc="upper left", fontsize=8)
ajouter_description(
    fig, "Figure 1 - Production et consommation sur les mêmes dates",
    f"Les deux séries sont comparées sur leurs {n} mois communs. La surface colorée entre les deux courbes est l'écart : en bleu quand la production "
    f"dépasse la consommation ({part_prod_sup:.0f} % des mois), en rouge dans le cas inverse. L'amplitude saisonnière (différence entre le mois médian le plus fort "
    f"et le plus faible, en % de la moyenne) est de {amp['Production']:.0f} % pour la production et de {amp['Consommation']:.0f} % pour la consommation. "
    f"Les pics isolés de la consommation correspondent aux mois d'anomalie étudiés plus loin.")
figures.append(fig)

# --- Figure 2 : écart et taux d'écart ---
fig, axes = plt.subplots(2, 1, figsize=FORMAT_PAGE, sharex=True)
axes[0].plot(df["Date"], df["Ecart"], color="lightsteelblue", lw=1, label="Écart mensuel")
axes[0].plot(df["Date"], df["Ecart_moy12"], color="#c44e52", lw=2, label="Moyenne glissante 12 mois")
axes[0].axhline(0, color="k", lw=0.8)
axes[0].set_ylabel("GWh")
axes[0].set_title("Figure 2 - Écart = Production - Consommation")
axes[0].legend(loc="upper left", fontsize=8)
axes[1].plot(df["Date"], df["Taux_ecart_pct"], color="lightsteelblue", lw=1, label="Taux d'écart mensuel")
axes[1].plot(df["Date"], df["Taux_moy12"], color="#c44e52", lw=2, label="Moyenne glissante 12 mois")
axes[1].axhline(0, color="k", lw=0.8)
axes[1].set_ylabel("% de la production")
axes[1].legend(loc="upper left", fontsize=8)
ajouter_description(
    fig, "Figure 2 - Évolution de l'écart et du taux d'écart",
    f"Haut : écart mensuel en GWh (bleu clair) et sa moyenne glissante sur 12 mois (rouge), qui retire la saisonnalité et montre la tendance de fond. "
    f"Bas : le même écart rapporté à la production, en %. L'écart médian est de {ecart_med:.0f} GWh, soit {taux_med:.1f} % de la production. "
    f"Les pointes vers le haut ou vers le bas qui sortent de la tendance sont les mois où l'écart est anormal.")
figures.append(fig)

# --- Figure 3 : écart par mois et par année ---
annees_completes = par_annee.index[par_annee["Nb_mois"] == 12]
fig, axes = plt.subplots(1, 2, figsize=FORMAT_PAGE)
axes[0].boxplot([df.loc[df["Mois"] == m, "Ecart"] for m in range(1, 13)])
axes[0].set_xticks(range(1, 13))
axes[0].set_xticklabels(MOIS, fontsize=8)
axes[0].axhline(0, color="k", lw=0.8)
axes[0].set_ylabel("GWh")
axes[0].set_title("Écart par mois de l'année")
axes[1].bar(range(len(annees_completes)), par_annee.loc[annees_completes, "Ecart_moyen"], color="#4c72b0")
axes[1].set_xticks(range(len(annees_completes)))
axes[1].set_xticklabels(annees_completes.astype(str), rotation=70, fontsize=8)
axes[1].set_ylabel("GWh")
axes[1].set_title("Écart moyen par année (années complètes)")
mois_max = int(df.groupby("Mois")["Ecart"].median().idxmax())
ajouter_description(
    fig, "Figure 3 - Saisonnalité et évolution annuelle de l'écart",
    f"À gauche : répartition de l'écart pour chaque mois de l'année ; l'écart est le plus élevé en {MOIS[mois_max - 1]} "
    f"(médiane de {df.groupby('Mois')['Ecart'].median().max():.0f} GWh), ce qui montre l'ampleur de la saisonnalité de l'écart. Les points isolés sont des mois atypiques. "
    f"À droite : écart moyen de chaque année complète (les années incomplètes sont exclues pour ne pas fausser la moyenne). "
    f"Cette saisonnalité justifie d'introduire les mois dans le modèle.")
figures.append(fig)

# --- Figure 4 : nuage de points consommation vs production ---
Xr = np.column_stack([np.ones(n), df["Consommation"].values])
b_r = huber(Xr, df["Production"].values)
fig, ax = plt.subplots(figsize=FORMAT_PAGE)
sc = ax.scatter(df["Consommation"], df["Production"], c=df["Annee"], cmap="viridis", s=22)
lo = min(df["Consommation"].min(), df["Production"].min())
hi = max(df["Consommation"].max(), df["Production"].max())
xs = np.array([lo, hi])
ax.plot(xs, xs, color="gray", ls="--", label="Production = Consommation")
ax.plot(xs, b_r[0] + b_r[1] * xs, color="#c44e52", lw=2,
        label=f"Régression robuste : P = {b_r[0]:.0f} + {b_r[1]:.2f} x C")
ax.set_xlabel("Consommation (GWh)")
ax.set_ylabel("Production (GWh)")
ax.set_title("Figure 4 - Production en fonction de la consommation")
ax.legend(loc="upper left", fontsize=8)
plt.colorbar(sc, ax=ax, label="Année")
ajouter_description(
    fig, "Figure 4 - Relation entre consommation et production",
    f"Chaque point est un mois (couleur = année). La droite grise en tirets est l'égalité production = consommation : les points au-dessus d'elle ont une "
    f"production supérieure à la consommation. La droite rouge est une régression robuste de la production sur la consommation (pente {b_r[1]:.2f}). "
    f"La corrélation de Pearson est de {corr:.2f}. Les points très à droite de la droite rouge sont des mois où la consommation relevée est anormalement haute.")
figures.append(fig)

# --- Figure 5 : comparaison des modèles ---
fig, ax = plt.subplots(figsize=FORMAT_PAGE)
pos = np.arange(len(comparaison))
w = 0.38
b1 = ax.bar(pos - w / 2, comparaison["MAE_echantillon"], w, color="#4c72b0", label="Erreur dans l'échantillon")
b2 = ax.bar(pos + w / 2, comparaison["MAE_hors_echantillon"], w, color="#dd8452",
            label=f"Erreur hors échantillon ({H} derniers mois)")
for bars in (b1, b2):
    for rect in bars:
        ax.text(rect.get_x() + rect.get_width() / 2, rect.get_height() + 2, f"{rect.get_height():.0f}",
                ha="center", fontsize=8)
ax.set_xticks(pos)
ax.set_xticklabels([textwrap.fill(m, 18) for m in comparaison["Modèle"]], fontsize=8)
ax.set_ylabel("Erreur absolue moyenne (GWh)")
ax.set_title("Figure 5 - Comparaison des modèles de l'écart")
ax.legend()
ajouter_description(
    fig, "Figure 5 - Comparaison des 4 modèles",
    f"Erreur absolue moyenne de chaque modèle : dans l'échantillon (bleu, sur toute la période) et hors échantillon (orange, modèle estimé sans les {H} derniers mois "
    f"puis testé sur ceux-ci). Seule l'erreur hors échantillon mesure la capacité à prévoir. Le modèle retenu est {meilleur}, avec {mae_best:.0f} GWh d'erreur "
    f"hors échantillon (R2 = {r2_best:.2f} sur toute la période). La régression de Huber limite l'influence des mois aberrants sur les coefficients.")
figures.append(fig)

# --- Figure 6 : écart observé vs modèle ---
fig, ax = plt.subplots(figsize=FORMAT_PAGE)
ax.plot(df["Date"], df["Ecart"], color="lightsteelblue", lw=1.2, label="Écart observé")
ax.plot(df["Date"], df["Ecart_modele"], color="#c44e52", lw=1.8, label=f"Modèle ({meilleur})")
ax.plot(df["Date"][~train], best["pred_test"], color="green", lw=1.8, ls="--",
        label="Prévision hors échantillon")
ax.axvspan(df["Date"][~train].iloc[0], df["Date"].iloc[-1], color="gray", alpha=0.12)
ax.scatter(anom["Date"], anom["Ecart"], color="red", s=45, zorder=5, label="Écart anormal")
ax.axhline(0, color="k", lw=0.8)
ax.set_ylabel("GWh")
ax.set_title("Figure 6 - Écart observé et modèle")
ax.legend(loc="upper left", fontsize=8)
ajouter_description(
    fig, "Figure 6 - Ajustement du modèle de l'écart",
    f"Bleu clair : écart observé. Rouge : écart reconstitué par le modèle {meilleur} à partir de la production, de la tendance et du mois. "
    f"La zone grisée correspond aux {H} derniers mois, mis de côté pour le test ; la courbe verte en tirets est l'écart prédit par un modèle estimé sans ces mois (en utilisant leur production réelle comme variable). "
    f"Le modèle reproduit bien la saisonnalité de l'écart ; les points rouges sont les mois où l'écart réel s'en éloigne trop.")
figures.append(fig)

# --- Figure 7 : résidu et Z robuste ---
fig, axes = plt.subplots(2, 1, figsize=FORMAT_PAGE, sharex=True)
axes[0].plot(df["Date"], df["Residu_modele"], color="#4c72b0", lw=1.2)
axes[0].axhline(0, color="k", lw=0.8)
axes[0].axhline(b_sup, color="red", ls=":", label=f"Bornes Z = ±{SEUIL_Z}")
axes[0].axhline(b_inf, color="red", ls=":")
axes[0].scatter(anom["Date"], anom["Residu_modele"], color="red", s=45, zorder=5, label="Anomalie")
axes[0].set_ylabel("GWh")
axes[0].set_title("Figure 7 - Résidu du modèle (écart observé - écart modélisé)")
axes[0].legend(loc="upper left", fontsize=8)
axes[1].bar(df["Date"], df["Z_robuste"], width=25, color=np.where(df["Anomalie"], "red", "#4c72b0"))
axes[1].axhline(SEUIL_Z, color="k", ls="--", lw=1)
axes[1].axhline(-SEUIL_Z, color="k", ls="--", lw=1)
axes[1].set_ylabel("Z robuste")
texte_paires = (f" Les paires de mois consécutifs de signes opposés ({', '.join(paires)}) suggèrent un décalage de comptabilisation d'un mois à l'autre."
                if paires else "")
ajouter_description(
    fig, "Figure 7 - Mois où l'écart est anormal",
    f"Haut : résidu du modèle, c'est-à-dire la part de l'écart que ni la production, ni la tendance, ni la saison n'expliquent. Bas : Z-score robuste du résidu "
    f"(0.6745 x (résidu - médiane) / MAD). Les {len(anom)} mois dépassant ±{SEUIL_Z} sont en rouge : {liste_anomalies()}.{texte_paires} "
    f"Le modèle tient compte de la production : un résidu très élevé signale donc un mois où la consommation relevée s'écarte du niveau attendu ; à vérifier dans la source.")
figures.append(fig)

# ----------------------------------------------------------------------------
# 5. EXPORT
# ----------------------------------------------------------------------------
with PdfPages(SORTIE / "Rapport_ecart.pdf") as pdf:
    for f in figures:
        pdf.savefig(f)

with pd.ExcelWriter(SORTIE / "Ecart_conso_prod.xlsx") as xl:
    df.to_excel(xl, sheet_name="Dataset", index=False)
    comparaison.to_excel(xl, sheet_name="Modeles", index=False)
    coef.to_excel(xl, sheet_name="Coefficients", index=False)

print(f"\nRapport PDF : {SORTIE / 'Rapport_ecart.pdf'}")
print(f"Excel       : {SORTIE / 'Ecart_conso_prod.xlsx'}")
plt.show()