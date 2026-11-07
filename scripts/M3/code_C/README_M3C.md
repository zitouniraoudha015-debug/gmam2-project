# M3 – C : benchmark dynamique (étapes 5 et 6), version finale 1.1

Entrées : les résultats de C (chocs, élasticité, saisonnalité, erreurs de prévision) et, pour la vérification, `countries_energy.csv` (dataset `668fd845312a`). Relancer : `python teip_finalize_m3c.py --data <dossier des CSV de C> --out <sortie> --energy countries_energy.csv`.
`model_version` = `m3-benchmark-1.1`. Un `run_id` propre (`m3c-…`) remplace celui d'A, qui était réutilisé.

## Ce qui a été corrigé par rapport à la version 1.0
1. **Clés en anglais** comme dans les autres fichiers : `country`, `country_name`, `year`, `shock_year`. Les codes sont en anglais (`down`/`up`/`stable`, `global`/`national`/`partial`/`tunisia_stable`, noms de méthodes) ; les textes lisibles sont en français (`*_fr`).
2. **`shocks_global_vs_national.csv` ne contient plus que la configuration retenue** (42 lignes : 14 pays × 3 chocs ; seuil 2 %, tendance sur 8 années avant le choc ; pour 2022, 2012-2019 sans les années Covid). Les 336 lignes des 8 configurations sont dans `metadata/shocks_all_configurations.csv`, le résumé dans `metadata/shocks_stability.csv`.
3. **Règle de classification explicite** (la v1.0 disait « partiel » pour la Tunisie quand elle allait à contre-courant ou restait sous le seuil) :
   - la Tunisie reste dans le seuil → `tunisia_stable` (pas de classement global ou national) ;
   - au moins la moitié des 14 pays dans le même sens que la Tunisie → `global` ;
   - la Tunisie seule dans son sens → `national` (les autres pays peuvent aller dans le sens opposé : colonne `n_opposite_to_tun`) ;
   - sinon `partial`.
   Les comptages sont recoupés avec ceux du fichier de C (aucune différence) et les écarts à la tendance de la configuration retenue sont recalculés depuis `countries_energy.csv` (écart maximal 0,005 point).
4. **Source de l'indice Covid** : `covid_stringency_mean` est la moyenne annuelle de `covid_stringency_monthly.csv` (indice de rigueur d'Oxford, OxCGRT, déjà dans le projet) ; indiqué dans `stringency_source`.
5. **Prévision** : méthodes codées (`naive`, `naive_drift`, `exponential_smoothing`, `arima_110_drift`, `seasonal_naive`, `trend_month_regression`), colonne `is_reference`, rapport `mase_vs_reference` au naïf du même pays et du même périmètre, `best_true_forecast`. La régression sur PIB et population observés est marquée **ex post** (`is_true_forecast = False`) et exclue du choix de la meilleure méthode. Les commentaires ne disent plus que le naïf est « meilleur que le naïf ».
6. **Saisonnalité** : amplitude définie (rapport pic/creux), période principale 2021-2025, et colonne `trough_months_within_0_04` avec `trough_is_unambiguous`.
7. **Élasticité** : indication `low_gdp_growth_unstable` (croissance du PIB sur 5 ans inférieure à 1 %/an) et `median_2021_2025_reliable` (au moins 3 valeurs).

## Résultats à retenir
- **2020 : choc global** (11 pays sur 14 sous la tendance, Tunisie −6,6 %), identique dans les 8 configurations.
- **2009 : la Tunisie est à contre-courant** (+5,0 % au-dessus de sa tendance, seule dans ce sens, alors que 12 pays sont en dessous) → `national` dans la configuration retenue. **Résultat fragile** : la classification est la même dans seulement 3 configurations sur 8 (avec la tendance sur toutes les années hors chocs : « global » aux seuils de 1 et 2 %, Tunisie dans le seuil à 3 et 5 %). À présenter comme dépendant de la méthode.
- **2022 : la Tunisie reste dans le seuil** (+1,8 %) → `tunisia_stable` (7 configurations sur 8 identiques).
- **Prévision annuelle (horizon 1 an, toutes années)** : pour la Tunisie, le lissage exponentiel est le meilleur (MASE 0,80, soit 0,70 fois le naïf). Pour l'Italie et la Libye, aucune méthode ne bat le naïf ; la France bat le naïf de peu (MASE 1,05). Le MASE d'une méthode est un rapport à l'erreur du naïf sur l'historique d'apprentissage.
- **Saisonnalité** : la Tunisie a un pic en juillet et un creux peu net (novembre, avril, décembre et mars sont à moins de 0,04 l'un de l'autre) ; elle ressemble surtout à l'Égypte (corrélation 0,94) et au Maroc (0,94), pas à la France (−0,59).

## Limites
- 14 pays (11 en mensuel) : à lire avec prudence ; Libye de moindre qualité.
- Tunisie : la demande mensuelle égale la production (pas de série d'importations mensuelle).
- Mensuel : 2025-2026 provisoires. Élasticité : valeur déjà publiée, pas de recalcul ; Tunisie 2021-2025 repose sur une seule valeur provisoire (2025).
- Règle « national » : la définition (Tunisie seule dans son sens) est une proposition à confirmer en groupe.

## Publication
- `data/clean/` : `shocks_global_vs_national.csv`, `benchmark_forecast_errors.csv` (livrables de C).
- `data/metadata/` : `shocks_all_configurations.csv`, `shocks_stability.csv`.
- Compléments (à publier dans `data/clean/` seulement si l'application les affiche) : `seasonality_profiles.csv`, `seasonality_summary.csv`, `elasticity_demand_gdp.csv`, `elasticity_summary.csv`.
