#!/usr/bin/env python3
"""TEIP - M3, member C: final, contract-compliant version of C's results (steps 5-6).

Reads C's CSV files (incl. shocks_stability.csv for the cross-check of counts) (French column names) and writes the published versions:
  - English key columns (country, country_name, year ...), French text columns (*_fr), English codes for categories
  - shocks_global_vs_national.csv : ONLY the retained configuration (42 rows); explicit rule for Tunisia stable / against the current
  - shocks_all_configurations.csv, shocks_stability.csv : sensitivity (metadata)
  - benchmark_forecast_errors.csv : method codes, reference flag, ex-post flag, MASE relative to the naive reference
  - seasonality_*.csv, elasticity_*.csv : renamed + reliability flags
Optionally recomputes the retained deviations from countries_energy.csv (--energy) as an independent check.

Usage: python teip_finalize_m3c.py --data <folder with C's csv> --out <output folder> [--energy countries_energy.csv]
"""
import argparse, hashlib
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--data", default="."); ap.add_argument("--out", default="."); ap.add_argument("--energy", default=None)
a = ap.parse_args(); data, out = Path(a.data), Path(a.out)
(out / "livrables_data_clean").mkdir(parents=True, exist_ok=True)
(out / "complementaires").mkdir(exist_ok=True); (out / "metadata").mkdir(exist_ok=True)

rd = lambda n: pd.read_csv(data / n)
shocks, fe = rd("shocks_global_vs_national.csv"), rd("benchmark_forecast_errors.csv")
ss, sp = rd("seasonality_summary.csv"), rd("seasonality_profiles.csv")
es, el = rd("elasticity_summary.csv"), rd("elasticity_demand_gdp.csv")
src_run, dataset_version = shocks.run_id.iloc[0], shocks.dataset_version.iloc[0]
MODEL_VERSION = "m3-benchmark-1.1"
ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
run_id = "m3c-%s-%s" % (ts, hashlib.sha1((dataset_version + src_run + MODEL_VERSION).encode()).hexdigest()[:8])
TRACE = dict(run_id=run_id, dataset_version=dataset_version, model_version=MODEL_VERSION)
fr = lambda x, nd=1: f"{x:.{nd}f}".replace(".", ",")
DIR = {"baisse": "down", "hausse": "up", "stable": "stable"}
DIR_FR = {"down": "sous la tendance", "up": "au-dessus de la tendance", "stable": "dans le seuil"}
METHOD_FR = {"pre_choc_8ans": "tendance sur les 8 années précédant le choc (pour 2022 : 2012-2019, sans les années Covid)",
             "toutes_annees_hors_chocs": "tendance sur toutes les années hors années de choc"}
METHOD = {"pre_choc_8ans": "pre_shock_8y", "toutes_annees_hors_chocs": "all_years_excl_shocks"}
CLASS_FR = {"global": "global", "national": "national", "partial": "partiel", "tunisia_stable": "sans écart tunisien"}

# ------------------------------------------------------------------ 1. shocks
s = shocks.rename(columns={"pays": "country", "nom_pays": "country_name", "annee_choc": "shock_year", "ecart_tendance_pct": "trend_gap_pct",
                           "seuil_pct": "threshold_pct", "n_pays": "n_countries", "stringency_covid_moyenne": "covid_stringency_mean",
                           "qualite_donnees": "data_quality", "configuration_retenue": "retained_configuration"})
s["gap_direction"] = s.sens_ecart.map(DIR); s["trend_method"] = s.methode_tendance.map(METHOD)
assert s.gap_direction.notna().all()
s = s.drop(columns=["sens_ecart", "classification", "methode_tendance", "part_pays_meme_sens", "commentaire", "run_id", "dataset_version", "model_version", "status"])
keys = ["shock_year", "trend_method", "threshold_pct"]

def classify(g):
    t = g[g.country == "TUN"].iloc[0]; n = len(g)
    n_dir = g.gap_direction.value_counts()
    r = dict(n_down=int(n_dir.get("down", 0)), n_up=int(n_dir.get("up", 0)), n_stable=int(n_dir.get("stable", 0)),
             tun_gap_pct=t.trend_gap_pct, tun_direction=t.gap_direction)
    if t.gap_direction == "stable":
        r.update(classification="tunisia_stable", n_same_as_tun=0, n_opposite_to_tun=0)
    else:
        same = int((g.gap_direction == t.gap_direction).sum()); opp = int((g.gap_direction == {"down": "up", "up": "down"}[t.gap_direction]).sum())
        cls = "global" if same / n >= 0.5 else ("national" if same == 1 else "partial")
        r.update(classification=cls, n_same_as_tun=same, n_opposite_to_tun=opp)
    r["share_same_as_tun"] = round(r["n_same_as_tun"] / n, 3); r["n_countries"] = n
    return pd.Series(r)

cl = s.groupby(keys).apply(classify, include_groups=False).reset_index()
# consistency with C's own counts (n_baisse / n_hausse) in the original file
chk = rd("shocks_stability.csv").rename(columns={"n_baisse": "nb", "n_hausse": "nh"})[["annee_choc", "methode_tendance", "seuil_pct", "nb", "nh"]]
chk["trend_method"] = chk.methode_tendance.map(METHOD); chk = chk.rename(columns={"annee_choc": "shock_year", "seuil_pct": "threshold_pct"})
m = cl.merge(chk, on=keys); assert (m.n_down == m.nb).all() and (m.n_up == m.nh).all(), "counts differ from C's file"
ret = s[s.retained_configuration].groupby("shock_year")[["trend_method", "threshold_pct"]].first().reset_index()
assert len(ret) == 3 and ret.threshold_pct.nunique() == 1 and ret.trend_method.nunique() == 1
cl = cl.merge(ret.assign(retained_configuration=True), on=keys, how="left"); cl["retained_configuration"] = cl.retained_configuration.fillna(False)
# stability of the classification across the 8 configurations of each shock year
retcls = cl[cl.retained_configuration].set_index("shock_year").classification
cl["agrees_with_retained"] = cl.shock_year.map(retcls) == cl.classification
agree = cl.groupby("shock_year").agg(n_configs=("agrees_with_retained", "size"), n_configs_same=("agrees_with_retained", "sum"))
oldc = (shocks.drop_duplicates(["annee_choc", "methode_tendance", "seuil_pct"])
        .assign(trend_method=lambda d: d.methode_tendance.map(METHOD))
        .rename(columns={"annee_choc": "shock_year", "seuil_pct": "threshold_pct", "classification": "old_classification_C"})
        [keys + ["old_classification_C"]])
cl = cl.merge(oldc, on=keys, how="left")
cl[["trend_method", "threshold_pct", "shock_year", "classification", "old_classification_C", "n_down", "n_up", "n_stable", "n_same_as_tun", "n_opposite_to_tun",
    "share_same_as_tun", "tun_gap_pct", "tun_direction", "retained_configuration", "agrees_with_retained"]].assign(**TRACE, status="SUCCEEDED").to_csv(out / "metadata" / "shocks_stability.csv", index=False)

full = s.merge(cl[keys + ["classification", "n_same_as_tun", "n_opposite_to_tun", "share_same_as_tun"]], on=keys)
full = full.merge(agree.reset_index(), on="shock_year")
def comment(r):
    y = r.shock_year; g = fr(abs(r.trend_gap_pct)); sgn = "+" if r.trend_gap_pct > 0 else "−"
    head = f"Demande {y} : {sgn}{g} % par rapport à la tendance ({DIR_FR[r.gap_direction]}, seuil {fr(r.threshold_pct,0)} %). "
    if r.classification == "tunisia_stable":
        tail = f"Choc {y} : la Tunisie reste dans le seuil, aucun classement global ou national ; {int(r.n_countries - 0)} pays comparés."
        tail = f"Choc {y} : la Tunisie reste dans le seuil, donc pas de classement global ou national."
    else:
        tail = (f"Choc {y} pour la Tunisie : {CLASS_FR[r.classification]} ({int(r.n_same_as_tun)} pays sur {int(r.n_countries)} dans le même sens que la Tunisie, "
                f"{int(r.n_opposite_to_tun)} en sens opposé).")
    return head + tail
full["comment_fr"] = full.apply(comment, axis=1)
full["classification_label_fr"] = full.classification.map(CLASS_FR)
full["trend_method_fr"] = full.trend_method.map({v: METHOD_FR[k] for k, v in METHOD.items()})
full["stringency_source"] = np.where(full.covid_stringency_mean.notna(), "OxCGRT (indice de rigueur d'Oxford) via covid_stringency_monthly.csv, moyenne annuelle", "")
cols = ["country", "country_name", "shock_year", "trend_gap_pct", "gap_direction", "classification", "classification_label_fr", "threshold_pct", "trend_method",
        "trend_method_fr", "n_countries", "n_same_as_tun", "share_same_as_tun", "n_opposite_to_tun", "n_configs_same", "n_configs", "covid_stringency_mean",
        "stringency_source", "data_quality", "comment_fr"]
full = full.assign(**TRACE, status="SUCCEEDED", retained_configuration=full.retained_configuration)
full[cols + list(TRACE) + ["status", "retained_configuration"]].to_csv(out / "metadata" / "shocks_all_configurations.csv", index=False)
final_shocks = full[full.retained_configuration][cols + list(TRACE) + ["status"]].sort_values(["shock_year", "country"])
assert len(final_shocks) == 42
final_shocks.to_csv(out / "livrables_data_clean" / "shocks_global_vs_national.csv", index=False)

# independent recomputation of the retained deviations (optional)
if a.energy:
    e = pd.read_csv(a.energy); d = e[e.indicator == "electricity_demand_twh"].pivot(index="year", columns="country", values="value")
    pre = {2009: range(2001, 2009), 2020: range(2012, 2020), 2022: range(2012, 2020)}
    worst = 0.0
    for _, r in final_shocks.iterrows():
        yrs = list(pre[r.shock_year]); b = np.polyfit(yrs, np.log(d.loc[yrs, r.country].values), 1)
        dev = 100 * (d.loc[r.shock_year, r.country] / np.exp(np.polyval(b, r.shock_year)) - 1); worst = max(worst, abs(dev - r.trend_gap_pct))
    print(f"retained deviations recomputed from countries_energy.csv: max abs difference = {worst:.3f} points")
    assert worst < 0.02

# ------------------------------------------------------------------ 2. forecast errors
M = {"naif": "naive", "naif_derive": "naive_drift", "lissage_exponentiel": "exponential_smoothing", "arima_110_derive": "arima_110_drift",
     "regression_pib_population": "regression_gdp_population_observed_ex_post", "naif_saisonnier": "seasonal_naive", "regression_tendance_mois": "trend_month_regression"}
M_FR = {"naive": "naïf (dernière valeur)", "naive_drift": "naïf avec dérive", "exponential_smoothing": "lissage exponentiel", "arima_110_drift": "ARIMA(1,1,0) avec dérive",
        "regression_gdp_population_observed_ex_post": "régression sur PIB et population observés (comparaison ex post, pas une vraie prévision)",
        "seasonal_naive": "naïf saisonnier (même mois de l'année précédente)", "trend_month_regression": "régression tendance + mois"}
f = fe.rename(columns={"pays": "country", "nom_pays": "country_name", "granularite": "granularity", "methode": "method", "perimetre": "scope",
                       "n_plis": "n_folds", "periode_test": "test_period", "donnees_provisoires_incluses": "provisional_data_included"})
f["method"] = f.method.map(M); f["granularity"] = f.granularity.map({"annuel": "annual", "mensuel": "monthly"})
f["scope"] = f.scope.map({"toutes_annees": "all_years", "hors_2020_2022": "excl_2020_2022", "toutes_periodes": "all_periods"})
assert f[["method", "granularity", "scope"]].notna().all().all()
f["method_label_fr"] = f.method.map(M_FR)
f["is_reference"] = f.method.isin(["naive", "seasonal_naive"])
f["is_true_forecast"] = f.method != "regression_gdp_population_observed_ex_post"
g = ["country", "granularity", "horizon", "scope"]
ref = f[f.is_reference].set_index(g).MASE.rename("ref_MASE")
f = f.join(ref, on=g); f["mase_vs_reference"] = (f.MASE / f.ref_MASE).round(3)
f["beats_reference"] = np.where(f.is_reference, pd.NA, f.mase_vs_reference < 1)
tf = f[f.is_true_forecast]; best = tf.loc[tf.groupby(g).MASE.idxmin()].index
f["best_true_forecast"] = f.index.isin(best)
def fe_comment(r):
    if r.is_reference:
        c = "Méthode de référence : le MASE compare l'erreur à celle du naïf sur l'historique d'apprentissage, une valeur proche de 1 est normale."
    elif not r.is_true_forecast:
        c = "Régresseurs PIB et population observés : comparaison ex post, pas une vraie prévision ; exclue du classement de la meilleure méthode. "
        c += f"Rapport au naïf : {fr(r.mase_vs_reference,2)}."
    else:
        c = (f"{'Meilleure' if r.mase_vs_reference < 1 else 'Pas meilleure'} que le naïf du même pays et du même périmètre "
             f"(rapport des MASE : {fr(r.mase_vs_reference,2)}).")
    if r.granularity == "monthly":
        c += " Fenêtre mensuelle 2020-01 à 2026-06, 2025-2026 provisoires" + (" ; Tunisie : demande mensuelle = production." if r.country == "TUN" else ".")
    return c
f["comment_fr"] = f.apply(fe_comment, axis=1)
f = f.drop(columns=["ref_MASE", "commentaire"], errors="ignore")
fcols = ["country", "country_name", "granularity", "method", "method_label_fr", "horizon", "scope", "n_folds", "MASE", "MAPE_pct", "mase_vs_reference", "beats_reference",
         "is_reference", "is_true_forecast", "best_true_forecast", "test_period", "provisional_data_included", "comment_fr"]
f[fcols].assign(**TRACE, status="SUCCEEDED").to_csv(out / "livrables_data_clean" / "benchmark_forecast_errors.csv", index=False)

# ------------------------------------------------------------------ 3. seasonality
TOL = 0.04
p = sp.rename(columns={"pays": "country", "nom_pays": "country_name", "periode": "period", "mois": "month", "indice_saisonnier": "seasonal_index"})
p = p.drop(columns=["run_id", "dataset_version", "model_version", "status"]).assign(**TRACE, status="SUCCEEDED")
p.to_csv(out / "complementaires" / "seasonality_profiles.csv", index=False)
low = p.groupby(["country", "period"]).apply(lambda d: ";".join(map(str, d.sort_values("seasonal_index").query("seasonal_index <= @d.seasonal_index.min() + @TOL").month)), include_groups=False).rename("trough_months_within_0_04")
high = p.groupby(["country", "period"]).apply(lambda d: ";".join(map(str, d.sort_values("seasonal_index", ascending=False).query("seasonal_index >= @d.seasonal_index.max() - @TOL").month)), include_groups=False).rename("peak_months_within_0_04")
s2 = ss.rename(columns={"pays": "country", "nom_pays": "country_name", "periode": "period", "mois_pic": "peak_month", "mois_creux": "trough_month",
                        "amplitude_pic_creux": "peak_trough_ratio", "saison_pic": "peak_season_fr", "correlation_avec_TUN": "correlation_with_tun",
                        "ecart_rmse_vs_TUN": "rmse_vs_tun", "annees_completes": "complete_years"})
s2["peak_season"] = s2.peak_season_fr.map({"été": "summer", "hiver": "winter", "mi-saison": "mid_season"})
s2 = s2.join(low, on=["country", "period"]).join(high, on=["country", "period"])
s2["trough_is_unambiguous"] = ~s2.trough_months_within_0_04.str.contains(";"); s2["main_period"] = s2.period == "2021_2025"
s2["comment_fr"] = ("Indice saisonnier = demande journalière moyenne du mois / demande journalière moyenne de l'année (moyenne des indices = 1). "
                    "Rapport pic/creux = indice du mois de pic / indice du mois de creux. Mois creux « ambigu » si plusieurs mois sont à moins de 0,04 du minimum. "
                    "Période principale : 2021-2025 (2020-2025 inclut l'année Covid). Tunisie : demande mensuelle = production, on compare donc des indices.")
s2 = s2.drop(columns=["commentaire", "run_id", "dataset_version", "model_version", "status"]).assign(**TRACE, status="SUCCEEDED")
s2.to_csv(out / "complementaires" / "seasonality_summary.csv", index=False)

# ------------------------------------------------------------------ 4. elasticity
e2 = el.rename(columns={"pays": "country", "nom_pays": "country_name", "annee": "year", "elasticite_5y": "elasticity_5y", "cagr_demande_pct": "demand_cagr_pct",
                        "cagr_pib_pct": "gdp_cagr_pct", "qualite_donnees": "data_quality"})
e2["origin"] = e2.origine.map({"fournie": "published_indicator"})
e2["low_gdp_growth_unstable"] = e2.gdp_cagr_pct.abs() < 1.0
e2["comment_fr"] = ("Élasticité = croissance annuelle moyenne de la demande / celle du PIB sur 5 ans, valeur déjà publiée dans countries_energy (demand_gdp_elasticity_5y) ; "
                    "non publiée si |croissance du PIB| < 0,5 %/an. Signalée « instable » si |croissance du PIB| < 1 %/an.")
e2 = e2.drop(columns=["origine", "commentaire", "run_id", "dataset_version", "model_version", "status"]).assign(**TRACE, status="SUCCEEDED")
e2.to_csv(out / "complementaires" / "elasticity_demand_gdp.csv", index=False)
prov = el[el.qualite_donnees == "provisional"].groupby("pays").size()
es2 = es.rename(columns={"pays": "country", "mediane_2010_2019": "median_2010_2019", "n_2010_2019": "n_2010_2019", "mediane_2021_2025": "median_2021_2025",
                         "n_2021_2025": "n_2021_2025", "rang_2010_2019": "rank_2010_2019"}).drop(columns=["run_id", "dataset_version", "model_version", "status"])
es2.insert(1, "country_name", es2.country.map(dict(zip(e2.country, e2.country_name))))
es2["median_2021_2025_reliable"] = es2.n_2021_2025 >= 3
es2["comment_fr"] = np.where(es2.median_2021_2025_reliable, "", "Médiane 2021-2025 fondée sur moins de 3 valeurs (provisoires pour 2025) : ne pas comparer.")
es2 = es2.assign(**TRACE, status="SUCCEEDED")
es2.to_csv(out / "complementaires" / "elasticity_summary.csv", index=False)

# ------------------------------------------------------------------ report
print("run_id", run_id)
print("\nShocks, retained configuration (new rule) vs C's original classification:")
print(cl[cl.retained_configuration][["shock_year", "tun_direction", "tun_gap_pct", "n_same_as_tun", "n_opposite_to_tun", "classification", "old_classification_C"]].to_string(index=False))
print("\nClassification changed in", int((cl.classification != cl.old_classification_C).sum()), "of", len(cl), "configurations")
print(agree.to_string())
print("\nForecast: best true forecast per country (annual, all_years, h=1)")
print(f[(f.granularity == "annual") & (f.scope == "all_years") & f.best_true_forecast][["country", "method", "MASE", "mase_vs_reference"]].to_string(index=False))
print("\nElasticity unstable rows:", int(e2.low_gdp_growth_unstable.sum()), "| summary not reliable:", list(es2[~es2.median_2021_2025_reliable].country))
print("TUN trough:", s2[s2.country == "TUN"][["period", "trough_month", "trough_months_within_0_04", "trough_is_unambiguous"]].to_string(index=False))
