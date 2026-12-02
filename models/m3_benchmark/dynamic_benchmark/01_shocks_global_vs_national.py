"""Étape 1 : chocs globaux ou nationaux (2009, 2020, 2022).
Produit : shocks_global_vs_national.csv et shocks_stability.csv
"""
from common import *

SHOCKS = [2009, 2020, 2022]
EXCL = {2009, 2010, 2020, 2021, 2022}   # années de choc et de rebond, exclues de la méthode alternative
THR = [1, 2, 3, 5]                      # seuils testés (en %)

try:
    cov = read_required("covid_stringency_monthly.csv")
    cov["year"] = cov.month.astype(str).str[:4].astype(int)
    cov_y = cov.groupby(["country", "year"]).value.mean()
except FileNotFoundError:
    cov_y = pd.Series(dtype=float)
    print("[M3-C] COVID stringency missing: publishing missing values, not guessed values.")


def pre_choc_years(Y):
    """Les 8 dernières années saines avant le choc Y."""
    return [y for y in range(2000, Y) if y not in {2009, 2010, 2020, 2021}][-8:]


def trend_forecast(c, years, Y):
    """Tendance log-linéaire ajustée sur `years`, prolongée jusqu'à l'année Y."""
    d = np.log(P.loc[c].electricity_demand_twh.reindex(years).values.astype(float))
    b = np.polyfit(years, d, 1)
    return np.exp(np.polyval(b, Y))


# --- écart à la tendance, par pays, année de choc et méthode de tendance
gaps = []
for Y in SHOCKS:
    for c in countries:
        actual = P.loc[(c, Y), "electricity_demand_twh"]
        if pd.isna(actual):
            continue
        for meth, ys in [("pre_choc_8ans", pre_choc_years(Y)),
                         ("toutes_annees_hors_chocs", [y for y in range(2000, Y) if y not in EXCL])]:
            ys = [y for y in ys if (c, y) in P.index and pd.notna(P.loc[(c, y), "electricity_demand_twh"]) and P.loc[(c,y), "electricity_demand_twh"] > 0]
            if len(ys) < 3:
                continue
            t = trend_forecast(c, ys, Y)
            gaps.append((c, Y, meth, (actual / t - 1) * 100, QF[(c, Y)]))
G = pd.DataFrame(gaps, columns=["pays", "annee_choc", "methode_tendance", "ecart_tendance_pct", "qualite_donnees"])

# --- règle global / national / partiel, testée pour chaque seuil et chaque méthode
rows, stab = [], []
for Y in SHOCKS:
    for meth in G.methode_tendance.unique():
        g = G[(G.annee_choc == Y) & (G.methode_tendance == meth)].copy()
        n = len(g)
        for thr in THR:
            g["sens"] = np.where(g.ecart_tendance_pct > thr, "hausse",
                                 np.where(g.ecart_tendance_pct < -thr, "baisse", "stable"))
            if g.empty or not (g.pays == "TUN").any():
                continue
            tun = g[g.pays == "TUN"].iloc[0]
            nb, nh = (g.sens == "baisse").sum(), (g.sens == "hausse").sum()
            same = int((g.sens == tun.sens).sum()) if tun.sens != "stable" else 0
            dom = "baisse" if nb >= nh else "hausse"
            nd = max(nb, nh)
            others = g[(g.pays != "TUN") & (g.sens != "stable")]
            if tun.sens != "stable" and len(others) == 0:
                lab = "national"                      # seule la Tunisie dévie
            elif same / n >= 0.5 and tun.sens != "stable":
                lab = "global"                        # >= moitié des pays dans le même sens que la Tunisie
            elif tun.sens == "stable":
                lab = "tunisia_stable"
            elif nd / n >= 0.5 and tun.sens != dom:
                lab = "partiel"                       # majorité d'un côté, Tunisie à part
            elif nd == 0 and tun.sens == "stable":
                lab = "aucun_choc"
            else:
                lab = "partiel"
            stab.append(dict(annee_choc=Y, methode_tendance=meth, seuil_pct=thr, classification=lab,
                             n_pays=n, n_baisse=nb, n_hausse=nh, part_meme_sens=round(same / n, 3),
                             tunisie_ecart_pct=round(tun.ecart_tendance_pct, 2), tunisie_sens=tun.sens))
            for _, r in g.iterrows():
                rows.append(dict(
                    pays=r.pays, nom_pays=NAME[r.pays], annee_choc=Y,
                    ecart_tendance_pct=round(r.ecart_tendance_pct, 2), sens_ecart=r.sens,
                    classification=lab, seuil_pct=thr, methode_tendance=meth,
                    part_pays_meme_sens=round(same / n, 3), n_pays=n,
                    stringency_covid_moyenne=round(cov_y.get((r.pays, Y), np.nan), 1) if Y in (2020, 2022) else np.nan,
                    qualite_donnees=r.qualite_donnees))

S, ST = pd.DataFrame(rows), pd.DataFrame(stab)


def commentaire(r):
    s = f"Demande {r.annee_choc} : {r.ecart_tendance_pct:+.1f} % par rapport à la tendance ; "
    s += "écart sous le seuil" if r.sens_ecart == "stable" else f"écart au-delà du seuil de {r.seuil_pct} % ({r.sens_ecart})"
    return s + f". Choc {r.annee_choc} classé « {r.classification} » ({r.part_pays_meme_sens*100:.0f} % des pays dans le même sens)."


S["commentaire"] = S.apply(commentaire, axis=1)
for df in (S, ST):
    addmeta(df)
    df["configuration_retenue"] = (df.methode_tendance == "pre_choc_8ans") & (df.seuil_pct == 2)
save(S, "shocks_global_vs_national.csv")
save(ST, "shocks_stability.csv")
print("OK :", len(S), "lignes (chocs),", len(ST), "lignes (stabilité)")
# Describe historically frequent annual growth interval (independent of shock residual threshold).
base = (P['electricity_demand_twh'].unstack('year') if 'electricity_demand_twh' in P else pd.DataFrame())
intervals=[]
for c in countries:
    if c not in base.index:
        continue
    growth=base.loc[c].pct_change(fill_method=None).mul(100)
    growth=growth[[y not in EXCL for y in growth.index]].dropna()
    if growth.empty:
        continue
    edges=np.arange(np.floor(growth.min()/2)*2, np.ceil(growth.max()/2)*2+2.01, 2)
    if len(edges)<2:
        continue
    cnt, bins=np.histogram(growth.values,bins=edges)
    ix=int(cnt.argmax())
    intervals.append(dict(country=c, country_name=NAME[c], interval_lower_pct=bins[ix],
        interval_upper_pct=bins[ix+1], count=int(cnt[ix]), observations=len(growth),
        definition='Modal 2-percentage-point bin of annual growth excluding shock and rebound years'))
if intervals:
    save(pd.DataFrame(intervals), 'shock_threshold_intervals.csv')
