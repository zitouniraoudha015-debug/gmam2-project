"""Lance les 4 scripts dans l'ordre. Usage : DATA_DIR=data OUT_DIR=outputs python run_all.py"""
import runpy
for s in ["01_shocks_global_vs_national.py", "02_elasticity_demand_gdp.py", "03_seasonality.py", "04_benchmark_forecast_errors.py"]:
    print("->", s); runpy.run_path(s)
