# analysis/

Builds the feature tables and the 5 website charts (JSON) from the team data.

> The STEG annual-report charts (cleaning, 63 charts in `outputs/kabil/gallery.html`, and the 6 final charts in `outputs/kabil/final/`) live in [`kabil/`](kabil/README.md) and have their own pipeline: `python -m analysis.kabil.run_all`, then `python -m analysis.kabil.final_charts`.

## Run (PowerShell, from the repo root, e.g. D:\gmam2-project)
    git pull
    pip install -r analysis\requirements.txt
    python analysis\run_all.py
    python analysis\check_charts.py
    start analysis\outputs\dashboard_charts.png

If `python` is not found, use `py` instead. Outputs go to `analysis\outputs\`:
- `features_monthly.csv`, `features_annual.csv`: derived-variable tables
- `charts/*.json` + `charts/index.json`: the 5 website charts (same schema for all; this is what the backend serves)
- `dashboard_charts.png`: preview image of the 5 charts

## Scripts
- `build_features.py`: raw data -> the two feature tables
- `build_charts.py`: feature tables -> chart JSON + preview image
- `check_charts.py`: automatic checks (files, table integrity, plausible ranges, JSON schema)
- `run_all.py`: runs the first two in order

## Inputs (read from data\)
sarra\teip-data\data\clean\{energy_tunisia,electricity_mix,weather_tunisia}.csv,
kabil\dataset_clean\datasets\electricity\electricity_peak_demand.csv,
dhia\openmeteo\master\observations.csv, dhia\worldbank\master\observations.csv,
dhia\ember\master\observations.csv (used by one check only).

## Known limits
- Temperature is a simple average of the 24 governorates, not population-weighted.
- The latest Ember months/year may be provisional.
- Net imports are recomputed as demand - generation (the indicator is missing from energy_tunisia.csv).
