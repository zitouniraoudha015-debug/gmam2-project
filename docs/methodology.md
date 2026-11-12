# Methodology

## Pipeline
```
data/raw/*.csv + data/external/steg_peak_demand.csv
        │  src/build_panel.py
        ▼
data/processed/tunisia_energy_panel.csv      one row per year, 2000–2025
data/processed/peers_carbon_intensity.csv    13 countries, latest year
        │  src/compute_kpis.py
        ▼
data/processed/kpis_annual.csv               six KPIs per year
data/processed/kpi_summary.json              definitions + values
        │  src/export_dashboard.py
        ▼
dashboard/data/kpis.js                       loaded by dashboard/index.html
```
`make all` runs the three steps and the tests. The processed files are then served by the FastAPI backend (`backend/`) to the React app (`frontend/`), and exported to a JS file for the static dashboard (`dashboard/`); both show the same numbers because they read the same `kpi_summary.json`. Every step is deterministic and reads only the files above.

## Conventions
- **Period:** calendar years 2000–2025, all 26 years kept. The tests fail if a year is missing or a value is empty.
- **Hours per year:** 8,760. Leap years have 8,784 hours, a 0.3% difference that is ignored.
- **Units:** energy in GWh, power in MW, GDP in constant 2015 US$.
- **Rounding:** the panel keeps 4 decimals, KPIs 2 decimals. Display rounding happens in the dashboard only.

## Validation (`tests/test_kpis.py`)
- all years present, no missing values
- the six KPI columns match the definitions
- percentage KPIs stay between 0 and 100
- import dependence equals (demand − generation) ÷ demand
- a hand-checked load factor value (2025)
- gas plus renewables generation does not exceed total generation
- renewable sources add up to the renewables total
- the peer file has 13 unique countries and Tunisia matches the panel
- each KPI has its own chart type
- the dashboard data file matches the CSV

## Limitations
1. **Mixed sources.** Ember, World Bank and STEG define things differently. The load factor mixes Ember demand with the STEG peak.
2. **Capacity is nameplate.** Gas utilisation is not corrected for outages, derating or fuel supply.
3. **Latest years can change.** Providers revise recent data; rerun the pipeline after refreshing `data/raw`.
4. **Association, not cause.** The KPIs describe what happened. The notes on the dashboard say what the data cannot explain.
5. **Peer years differ.** Jordan, Algeria and Libya are shown for 2024 (latest available); the others for 2025.
6. **Domestic view.** Renewables share and carbon intensity describe domestic generation, not imported electricity.
