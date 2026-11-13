"""Étape 2 : élasticité demande-PIB sur 5 ans.
Produit : elasticity_demand_gdp.csv et elasticity_summary.csv
Élasticité = croissance annuelle moyenne de la demande / croissance annuelle moyenne du PIB total (5 ans).
La valeur fournie (demand_gdp_elasticity_5y) est conservée ; on complète les années manquantes,
sauf si |croissance du PIB| < 0,5 %/an (élasticité non significative -> pas de ligne).
"""
from common import *

el = []
for c in countries:
    d = P.loc[c]
    gdp = d.gdp_per_capita_constant_usd * d.population   # PIB total
    dem = d.electricity_demand_twh
    for y in range(2005, 2026):
        if any(pd.isna(x) for x in (dem.get(y), dem.get(y - 5), gdp.get(y), gdp.get(y - 5))):
            continue
        cd = ((dem[y] / dem[y - 5]) ** 0.2 - 1) * 100
        cg = ((gdp[y] / gdp[y - 5]) ** 0.2 - 1) * 100
        fournie = d.demand_gdp_elasticity_5y.get(y)
        if abs(cg) < 0.5:
            continue
        if not pd.isna(fournie):
            v, src = fournie, "fournie"
        elif abs(cg) >= 0.5:
            v, src = cd / cg, "calculee"
        else:
            continue
        el.append(dict(pays=c, nom_pays=NAME[c], annee=y, elasticite_5y=round(v, 3),
                       cagr_demande_pct=round(cd, 2), cagr_pib_pct=round(cg, 2),
                       origine=src, qualite_donnees=QF[(c, y)]))
EL = addmeta(pd.DataFrame(el))
EL["commentaire"] = ("Élasticité = croissance annuelle moyenne de la demande / celle du PIB sur 5 ans ; "
                     "non publiée si |croissance du PIB| < 0,5 %/an.")
save(EL, "elasticity_demand_gdp.csv")


def per(a, b):
    return EL[(EL.annee >= a) & (EL.annee <= b)].groupby("pays").elasticite_5y.agg(["median", "count"])


s1, s2 = per(2010, 2019), per(2021, 2025)
ES = pd.DataFrame({"mediane_2010_2019": s1["median"], "n_2010_2019": s1["count"],
                   "mediane_2021_2025": s2["median"], "n_2021_2025": s2["count"]}).round(2).reset_index()
ES["rang_2010_2019"] = pd.to_numeric(ES.mediane_2010_2019, errors="coerce").rank(ascending=False, method="min").astype("Int64")
save(ES, "elasticity_summary.csv")
print("OK :", len(EL), "lignes (élasticité),", len(ES), "pays (résumé)")