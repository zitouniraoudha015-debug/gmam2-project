"""Runs the whole analysis. From the repo root:  python analysis/run_all.py
Reads  data/   and writes  analysis/outputs/  (feature tables, 5 website charts as JSON + preview image)."""
import subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
OUT = HERE / "outputs"

REQUIRED = [
    "sarra/teip-data/data/clean/energy_tunisia.csv",
    "sarra/teip-data/data/clean/electricity_mix.csv",
    "sarra/teip-data/data/clean/weather_tunisia.csv",
    "kabil/dataset_clean/datasets/electricity/electricity_peak_demand.csv",
    "dhia/openmeteo/master/observations.csv",
    "dhia/worldbank/master/observations.csv",
]
missing = [f for f in REQUIRED if not (DATA / f).exists()]
if missing:
    print("Missing input files (run `git pull`, or check the folder names):")
    for f in missing:
        print("  -", DATA / f)
    sys.exit(1)

OUT.mkdir(parents=True, exist_ok=True)
steps = [
    ("features (monthly + annual)", [str(HERE / "build_features.py"), str(DATA), str(DATA / "dhia"), str(DATA / "dhia"), str(OUT)]),
    ("website charts (5 JSON + preview)", [str(HERE / "build_charts.py"), str(OUT)]),
]
for name, args in steps:
    print(f"\n== {name}")
    r = subprocess.run([sys.executable] + args)
    if r.returncode != 0:
        print(f"FAILED at step: {name}")
        sys.exit(r.returncode)
print("\nDone. Outputs in", OUT)
print("Now run:  python analysis/check_charts.py")
