# Scripts - Tâche C (M3, benchmark dynamique)

Dépendances : `pip install pandas numpy statsmodels`

Données d'entrée (dans DATA_DIR) : countries_energy.csv, demand_monthly_countries.csv, covid_stringency_monthly.csv,
countries_reference.csv, m3_design.json.

| Script | CSV produits |
|---|---|
| 01_shocks_global_vs_national.py | shocks_global_vs_national.csv, shocks_stability.csv |
| 02_elasticity_demand_gdp.py | elasticity_demand_gdp.csv, elasticity_summary.csv |
| 03_seasonality.py | seasonality_profiles.csv, seasonality_summary.csv |
| 04_benchmark_forecast_errors.py | benchmark_forecast_errors.csv |

Lancement : `DATA_DIR=chemin/des/donnees OUT_DIR=sortie python run_all.py`
