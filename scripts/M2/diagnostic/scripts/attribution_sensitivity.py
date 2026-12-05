r"""python scripts\attribution_sensitivity.py <liste_anomalies_a_diagnostiquer.csv> <M2 STL output folder>
Re-runs the class-level driver tests on sub-periods to check whether a driver is only 'significant' because anomalies and the
driver are both extreme in the same years (e.g. COVID 2020 and the 2021-2023 energy-price crisis).
Writes data/processed/attribution_sensitivity.csv"""
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.event_analysis.anomaly_windows import load_anomaly_list
from src.event_analysis.attribution import build_driver_table, class_level_tests

if len(sys.argv) != 3: sys.exit(__doc__)
P = Path("data/processed")
anoms = load_anomaly_list(sys.argv[1])
drivers = build_driver_table(pd.read_csv(P / "climate_monthly_index.csv"), pd.read_csv(P / "economic_monthly_index.csv"),
                             pd.read_csv(P / "acled_monthly_index.csv"))
pools = {}
for s, folder in {"consommation": "consumption", "production": "production"}.items():
    d = pd.read_csv(Path(sys.argv[2]) / folder / "detector_stl.csv", usecols=["month"])
    pools[s] = pd.DatetimeIndex(pd.PeriodIndex(d["month"], freq="M").to_timestamp())
SCEN = {"all_years": lambda y: y > 0, "excl_2020_2023": lambda y: ~y.between(2020, 2023),
        "pre_2020_only": lambda y: y < 2020, "post_2023_plus": lambda y: y >= 2023}
rows = []
for name, keep in SCEN.items():
    a = anoms[keep(anoms["month"].dt.year)]
    pl = {k: v[keep(pd.Series(v.year, index=v)).to_numpy()] for k, v in pools.items()}
    t = class_level_tests(a, drivers, pl); t["scenario"] = name; rows.append(t)
out = pd.concat(rows, ignore_index=True)
out.to_csv(P / "attribution_sensitivity.csv", index=False)
show = out[out.driver.isin(["gas_yoy_abs_z", "oil_yoy_abs_z", "weather_stress_z"])]
print(show[["scenario", "series", "driver", "n_flagged", "observed_mean", "null_mean", "p_value", "p_holm"]].round(3).to_string(index=False))