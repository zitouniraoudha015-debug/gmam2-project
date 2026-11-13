"""Étape 3 : saisonnalité des 11 pays mensuels (profils en indices, pas en niveaux).
Produit : seasonality_profiles.csv et seasonality_summary.csv
Indice = demande journalière (GWh/jour) du mois / moyenne de l'année. Seules les années complètes (12 mois) servent.
Tunisie : demande mensuelle = production (pas d'imports), d'où la comparaison par indices.
"""
from common import *

m = read_required("demand_monthly_countries.csv")
validate(m, ['country','month','indicator','value'], 'demand_monthly_countries.csv')
m = m[m.indicator == "electricity_demand_gwh_per_day"].copy()
m["year"] = m.month.str[:4].astype(int)
m["mo"] = m.month.str[5:].astype(int)
full = m.groupby(["country", "year"]).mo.nunique()
full = full[full == 12].index
m = m.set_index(["country", "year"])
m = m.loc[m.index.isin(full)].reset_index()
m["idx"] = m.value / m.groupby(["country", "year"]).value.transform("mean")

prof, summ = [], []
for name, (a, b) in {"2021_2025": (2021, 2025), "2020_2025": (2020, 2025)}.items():   # 2021-2025 = sans Covid
    q = m[(m.year >= a) & (m.year <= b)].groupby(["country", "mo"]).idx.mean().unstack()
    if 'TUN' not in q.index:
        raise ValueError('Tunisia has no complete monthly year for seasonal comparison')
    for c in q.index:
        if q.loc[c].isna().any() or q.loc['TUN'].isna().any():
            continue
        for mo in q.columns:
            prof.append(dict(pays=c, nom_pays=NAME[c], periode=name, mois=mo,
                             indice_saisonnier=round(q.loc[c, mo], 4)))
        pk, tr = int(q.loc[c].idxmax()), int(q.loc[c].idxmin())
        summ.append(dict(
            pays=c, nom_pays=NAME[c], periode=name, mois_pic=pk, mois_creux=tr,
            amplitude_pic_creux=round(q.loc[c].max() / q.loc[c].min(), 3),
            saison_pic="été" if pk in (6, 7, 8, 9) else "hiver" if pk in (11, 12, 1, 2) else "mi-saison",
            correlation_avec_TUN=round(np.corrcoef(q.loc[c], q.loc["TUN"])[0, 1], 3),
            ecart_rmse_vs_TUN=round(np.sqrt(((q.loc[c] - q.loc["TUN"]) ** 2).mean()), 4),
            annees_completes=int(((m.country == c) & (m.year >= a) & (m.year <= b)).sum() / 12)))
PR, SM = addmeta(pd.DataFrame(prof)), addmeta(pd.DataFrame(summ))
SM["commentaire"] = ("Profil = demande journalière du mois / moyenne de l'année ; Tunisie : demande mensuelle = production "
                     "(pas d'imports), on compare donc des indices.")
save(PR, "seasonality_profiles.csv")
save(SM, "seasonality_summary.csv")
print("OK :", len(PR), "lignes (profils),", len(SM), "lignes (résumé)")