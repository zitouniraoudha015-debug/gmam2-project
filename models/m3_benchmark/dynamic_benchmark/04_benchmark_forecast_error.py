"""Étape 4 : benchmark de prévision, même pipeline pour chaque pays.
Produit : benchmark_forecast_errors.csv  (MASE et MAPE par pays et par méthode)

Annuel (14 pays, 2000-2024, 2025 provisoire exclu) : fenêtre croissante, horizon 1 an, test 2010-2024.
  méthodes : naïf, naïf avec dérive, lissage exponentiel amorti, ARIMA(1,1,0) avec dérive,
             régression log(demande) ~ log(PIB/hab) + log(population) (régresseurs observés : comparaison ex post).
Mensuel (11 pays, 2020-01 à 2026-06) : fenêtre croissante (36 mois minimum), horizons 1 et 12 mois.
  méthodes : naïf saisonnier, Holt-Winters amorti additif, régression tendance + mois.
MASE : erreur absolue / erreur absolue moyenne du naïf (saisonnier en mensuel) sur la période d'entraînement.
"""
from common import *
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.arima.model import ARIMA

SHOCK_YEARS = {2020, 2021, 2022}


def mase_mape(errs, scales, act):
    return np.mean(np.abs(errs) / scales), np.mean(np.abs(errs) / np.abs(act)) * 100


out = []
# ------------------------- ANNUEL -------------------------
for c in countries:
    d = P.loc[c].loc[2000:2024]
    y = d.electricity_demand_twh.dropna()
    X = d[["gdp_per_capita_constant_usd", "population"]]
    yrs, res = list(y.index), {}
    for i in range(10, len(yrs)):
        tr, ty, act = y.iloc[:i], yrs[i], y.iloc[i]
        sc = np.mean(np.abs(np.diff(tr.values)))
        fc = {"naif": tr.iloc[-1],
              "naif_derive": tr.iloc[-1] + (tr.iloc[-1] - tr.iloc[0]) / (len(tr) - 1)}
        try:
            fc["lissage_exponentiel"] = float(ExponentialSmoothing(
                tr.values, trend="add", damped_trend=True, initialization_method="estimated").fit().forecast(1)[0])
        except Exception:
            pass
        try:
            fc["arima_110_derive"] = float(ARIMA(tr.values, order=(1, 1, 0), trend="t").fit().forecast(1)[0])
        except Exception:
            pass
        try:
            Xt = np.column_stack([np.ones(i), np.log(X.iloc[:i].gdp_per_capita_constant_usd), np.log(X.iloc[:i].population)])
            b = np.linalg.lstsq(Xt, np.log(tr.values), rcond=None)[0]
            xn = np.array([1, np.log(X.iloc[i].gdp_per_capita_constant_usd), np.log(X.iloc[i].population)])
            fc["regression_pib_population"] = float(np.exp(xn @ b))
        except Exception:
            pass
        for k, v in fc.items():
            res.setdefault(k, []).append((ty, act - v, sc, act))
    for k, L in res.items():
        for pm, flt in [("toutes_annees", lambda t: True), ("hors_2020_2022", lambda t: t not in SHOCK_YEARS)]:
            Z = [z for z in L if flt(z[0])]
            if len(Z) < 3:
                continue
            ms, mp = mase_mape(np.array([z[1] for z in Z]), np.array([z[2] for z in Z]), np.array([z[3] for z in Z]))
            out.append(dict(pays=c, nom_pays=NAME[c], granularite="annuel", methode=k, horizon=1, perimetre=pm,
                            n_plis=len(Z), MASE=round(ms, 3), MAPE_pct=round(mp, 2),
                            periode_test=f"{Z[0][0]}-{Z[-1][0]}", donnees_provisoires_incluses=False))

# ------------------------- MENSUEL -------------------------
raw = read_required("demand_monthly_countries.csv")
validate(raw, ['country','month','indicator','value'], 'demand_monthly_countries.csv')
for c in sorted(raw.country.unique()):
    mm = raw[(raw.country == c) & (raw.indicator == "electricity_demand_gwh_per_day")].sort_values("month")
    y, N, mon = mm.value.values, len(mm), mm.month.str[5:].astype(int).values
    for h in (1, 12):
        res = {}
        for o in range(35, N - h):
            t, tr, act = o + h, y[:o + 1], y[o + h]
            sc = np.mean(np.abs(tr[12:] - tr[:-12]))
            fc = {"naif_saisonnier": y[t - 12] if t - 12 <= o else y[o + h - 12]}
            try:
                fc["lissage_exponentiel"] = float(ExponentialSmoothing(
                    tr, trend="add", damped_trend=True, seasonal="add", seasonal_periods=12,
                    initialization_method="estimated").fit().forecast(h)[-1])
            except Exception:
                pass
            try:
                n = len(tr)
                Xt = np.column_stack([np.arange(n), np.eye(12)[mon[:n] - 1]])
                b = np.linalg.lstsq(Xt, tr, rcond=None)[0]
                fc["regression_tendance_mois"] = float(np.concatenate([[t], np.eye(12)[mon[t] - 1]]) @ b)
            except Exception:
                pass
            for k, v in fc.items():
                res.setdefault(k, []).append((mm.month.iloc[t], act - v, sc, act))
        for k, L in res.items():
            if len(L) < 3:
                continue
            ms, mp = mase_mape(np.array([z[1] for z in L]), np.array([z[2] for z in L]), np.array([z[3] for z in L]))
            out.append(dict(pays=c, nom_pays=NAME[c], granularite="mensuel", methode=k, horizon=h,
                            perimetre="toutes_periodes", n_plis=len(L), MASE=round(ms, 3), MAPE_pct=round(mp, 2),
                            periode_test=f"{L[0][0]}..{L[-1][0]}", donnees_provisoires_incluses=True))

F = pd.DataFrame(out)


def commentaire(r):
    s = "Régresseurs PIB/population observés (comparaison ex post, pas une vraie prévision). " if r.methode == "regression_pib_population" else ""
    if r.granularite == "mensuel":
        s += "Fenêtre mensuelle 2020-01 à 2026-06, 2025-2026 provisoires. " + ("Tunisie : demande = production. " if r.pays == "TUN" else "")
    return (s + ("MASE < 1 : meilleur que le naïf." if r.MASE < 1 else "MASE ≥ 1 : pas meilleur que le naïf.")).strip()


if F.empty:
    raise ValueError("No forecast benchmark results: check lengths and indicators")
F['is_reference'] = ((F.granularite == 'annuel') & (F.methode == 'naif')) | ((F.granularite == 'mensuel') & (F.methode == 'naif_saisonnier'))
F['is_true_forecast'] = F.methode != 'regression_pib_population'
F['is_ex_post'] = ~F['is_true_forecast']
F['mase_vs_reference'] = np.nan
F['best_true_forecast'] = False
for _, indices in F.groupby(['pays','granularite','horizon','perimetre']).groups.items():
    idx=list(indices)
    subset=F.loc[idx]
    baseline=subset[subset.is_reference]
    if baseline.empty:
        continue
    score=float(baseline.MASE.iloc[0])
    if score > 0:
        F.loc[idx,'mase_vs_reference'] = subset.MASE / score
    candidate=subset[subset.is_true_forecast]
    if not candidate.empty:
        F.loc[candidate.MASE.idxmin(),'best_true_forecast'] = True
F['commentaire'] = F.apply(commentaire, axis=1)
save(F, "benchmark_forecast_errors.csv")
print("OK :", len(F), "lignes (erreurs de prévision)")