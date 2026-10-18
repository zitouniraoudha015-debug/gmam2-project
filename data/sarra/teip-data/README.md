# TEIP - Tunisia clean datasets (schema 1.0.0)

Built 2026-10-17T18:42:11Z by `teip-build-1.0`. Country key: ISO3 `TUN`.

| File (data/clean) | Rows | Period | Size |
|---|---|---|---|
| `electricity_mix.csv` | 1,226 | 2000 to 2025-12 | 0.2 MB |
| `energy_tunisia.csv` | 2,408 | 1750 to 2025-12 | 0.4 MB |
| `macro_tunisia.csv` | 257 | 1960 to 2025 | 0.1 MB |
| `weather_tunisia.csv` | 622,560 | 2009-01-01 to 2026-10-03 | 27.0 MB |
| `weather_locations.csv` | 24 | - | 0.00 MB |

## Rules
- Long (tidy) format: a new indicator adds rows, never columns.
- A missing value has no row. It is never written as 0.
- Electricity in GWh, capacity in MW, emissions in MtCO2 (MtCO2e for CO2-equivalent), temperature in degC, precipitation in mm.
- `quality_flag`: `provisional` = latest period of the source release (may be revised).
- One source per indicator. Provenance on every row (`source_id`, `source_url`, `retrieved_at`).
- Details: `data/metadata/` (data_dictionary_indicators.csv, data_dictionary_columns.csv, source_catalog.json,
  snapshot_manifest.json, coverage_report.csv, validation_report.json).

## Known limitations
- weather_daily_slim: provenance not documented; units confirmed by the team, not by the file.
  Coordinates are governorate capitals (approximate, ~0.05 degree). The last days of the file may be provisional.
- Licences: Ember and OWID are CC BY 4.0 (attribution required). World Bank terms to verify. Weather file licence unknown.
- Raw downloads are in data/raw (ignored by git); rerun the notebook to rebuild.

```python
import pandas as pd
energy = pd.read_csv("data/clean/energy_tunisia.csv")
wide = energy[energy.indicator == "electricity_demand"].pivot(index="period", columns="frequency", values="value")
```

<!-- solar_wind:start -->
## solar_wind_tunisia (added 2026-10-17T18:42:21Z, `teip-build-solar-wind-1.0`)
NASA POWER monthly means 1981-2024 for the 24 governorate coordinates of `weather_locations.csv`:
49,824 rows; parameters: solar_irradiance_all_sky, temperature_2m, wind_speed_10m, wind_speed_50m.
Limits: coarse model grid (~0.5 degree), so only 13 distinct series exist for 24 governorates (nearby ones share a
grid cell); values are model-based resource indications, not site measurements; licence/acknowledgement to verify.
<!-- solar_wind:end -->

<!-- countries_energy:start -->
## countries_energy (added 2026-10-17T18:42:24Z, `teip-build-countries-1.0`)
Tunisia + 12 comparison countries (DZA, EGY, LBY, MAR, JOR, TUR, AZE, MDA, ITA, ESP, THA, MEX), 3,340 rows, years 2000-2025.
Join key: ISO3 `country` (never country names). 10 comparable indicators, one source per indicator:
- `gdp_per_capita_constant_usd` (constant_USD) - worldbank_wdi
- `industry_value_added_share_gdp` (percent_of_GDP) - worldbank_wdi
- `electricity_demand_per_capita` (kWh_per_person) - ember_yearly
- `gas_share_electricity` (percent_of_generation) - ember_yearly
- `renewables_share_electricity` (percent_of_generation) - ember_yearly
- `solar_share_electricity` (percent_of_generation) - ember_yearly
- `wind_share_electricity` (percent_of_generation) - ember_yearly
- `power_co2_intensity` (gCO2_per_kWh) - ember_yearly
- `net_electricity_imports_share_demand` (percent_of_demand) - ember_yearly
- `primary_energy_per_capita` (kWh_per_person) - owid_energy

Notes: renewables share is a share of ELECTRICITY (not of total energy) and excludes nuclear; GDP per capita is in
constant US$ (not PPP); solar and wind shares are subsets of the renewables share; net imports share is derived from Ember. Coverage per country/indicator:
`data/metadata/countries_coverage_report.csv`; benchmark-window completeness:
`data/metadata/countries_coverage_matrix_2018_2022.csv`.
<!-- countries_energy:end -->

## Additional note on NASA POWER coverage

NASA POWER all-sky solar irradiance starts in January 1984; temperature and wind start in January 1981. The 864 missing rows (24 locations × 36 months) are intentionally absent, never filled with zeros.
## Additional note on installed capacity vs generation

Installed capacity (`electricity_mix.csv`, from Ember) was cross-checked against IRENA electricity statistics (ELECSTAT 2026_H2; see `data/metadata/irena_vs_ember.csv`). Recent capacity agrees within about 1% for solar and gas; the 2-6% gaps for wind and hydro come from Ember rounding to 10 MW; gas capacity differs by one year in timing around 2020. IRENA reports about 660 MW of oil capacity that Ember does not include (IRENA non-renewable total 6,072 MW vs Ember fossil 5,450 MW in 2025).

Solar generation is the open issue: solar capacity grew from about 200 MW (2022) to about 890 MW (2025) while generation stayed low (Ember 0.56 TWh in 2025; IRENA 0.61 TWh in 2024), an implied capacity factor of about 0.08-0.11 (expected 0.20-0.27). Off-grid solar is only about 9 MW, so it does not explain the gap, and both sources agree for 2021-2024, so it is not an Ember artifact (older years differ: in 2018-2019 IRENA solar generation is about twice Ember's). Possible causes: late commissioning of new plants, or generation not captured in national statistics. To be cross-checked against STEG/ANME reports. Do not calibrate solar capacity factors on 2023-2025.


