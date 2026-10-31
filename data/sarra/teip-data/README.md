# TEIP - Tunisia Energy Intelligence Platform: clean datasets (schema 1.0.0)

Analysis-ready datasets for studying how much solar and wind Tunisia could add to its electricity system, and what that would change for gas dependence, CO2 emissions and electricity imports.

Built 2026-10-17T18:42:11Z by teip-build-1.0 (solar/wind: teip-build-solar-wind-1.0, country comparison: teip-build-countries-1.0). Country key: ISO3 `TUN`.

## Why these datasets

The project answers one question: how much solar and wind can Tunisia add by around 2035, and what would it change? Three analysis blocks need data, and every dataset below exists to feed one of them:

1. **Demand forecasting**: monthly electricity demand, with weather and economic drivers (`energy_tunisia`, `macro_tunisia`, `weather_tunisia`, `weather_locations`).
2. **Comparison with similar countries**: benchmark Tunisia against 12 countries and learn from their trajectories (`countries_energy`, `countries_reference`).
3. **Scenario analysis**: start from the current power system and resource potential (`electricity_mix`, `solar_wind_tunisia`, plus trajectories from `countries_energy`).

All files follow the same contract, so any of them can be joined and compared without cleaning.

## Datasets: sources, reason for the choice, purpose

Source choice follows three criteria: open licence, the same methodology for Tunisia and the comparison countries, and the longest consistent history available.

| Dataset (data/clean) | Rows | Period | Built from | Why this source | Purpose |
|---|---|---|---|---|---|
| electricity_mix.csv | 1,226 | 2000 to 2025-12 | Ember yearly and monthly electricity data: generation by technology, installed capacity (yearly), power-sector CO2 by fuel | Ember is electricity-specific, open (CC BY 4.0), monthly and yearly, and uses one method for every country | Baseline of the Tunisian power system: shares of gas, solar and wind, and installed capacity. Starting point of the scenarios and the measure of gas dependence. |
| energy_tunisia.csv | 2,408 | 1750 to 2025-12 | Ember (total generation, electricity demand, net imports, power-sector emissions, CO2 intensity); Our World in Data energy and CO2 datasets (primary energy, fuel production, CO2 and greenhouse gases); World Bank WDI (electricity access, energy use per capita, net energy imports, electricity consumption per capita) | Ember gives monthly demand; Our World in Data gives the longest national energy and CO2 history; World Bank gives standard national indicators | Electricity demand (annual and monthly) is the target of the forecasting block. Net imports and CO2 intensity are outputs of the scenarios. The other series give national energy and emissions context. |
| macro_tunisia.csv | 257 | 1960 to 2025 | World Bank WDI: GDP (current and constant), population, industry value added share of GDP | Standard, comparable and documented economic indicators with a long history | Economic drivers of electricity demand: explanatory variables for the forecast and growth assumptions toward 2035. |
| weather_tunisia.csv | 622,560 | 2009-01-01 to 2026-10-03 | Daily weather by governorate (file `weather_daily_slim`, origin not documented): temperature (max, min, mean) and precipitation | The only daily, governorate-level weather series available to the project | Weather features for the demand forecast. |
| weather_locations.csv | 24 | - | Governorate capitals with approximate coordinates and ISO 3166-2 codes, entered manually for this project | Needed to link weather and NASA series to a governorate | Location table for `weather_tunisia` and `solar_wind_tunisia`. |
| solar_wind_tunisia.csv | 49,824 | 1981 to 2024 | NASA POWER monthly point data (community RE): all-sky solar irradiance, temperature at 2 m, wind speed at 10 m and 50 m, at the 24 governorate coordinates | Global model with one consistent method, 44 full years and no gaps, free to use; local station records are not available | Regional solar and wind resource for the scenarios. It shows where resources are, not how much capacity to build. It is not used for demand. |
| countries_energy.csv | 3,340 | 2000 to 2025 | Ember yearly (demand per capita; gas, renewables, solar and wind shares of electricity; power CO2 intensity; net imports share); World Bank WDI (GDP per capita, industry share); Our World in Data energy (primary energy per capita) | Same sources and definitions for all 13 countries, so values are directly comparable | Comparison block: benchmark Tunisia against 12 countries (2018-2022 window), find similar countries, and see how fast others raised solar and wind. Gives realistic trajectories for the scenarios. |
| countries_reference.csv | 13 | - | List of the 13 countries (ISO3, name, region, role) defined for this project | Names must never be used as join keys | Lookup table. Marks Tunisia as target and the other 12 as comparators, and provides regions for grouping. |

Comparison countries: Algeria, Egypt, Libya, Morocco (North Africa), Jordan, Turkiye, Azerbaijan, Moldova, Italy, Spain, Thailand and Mexico, selected as regional neighbours and middle-income or Mediterranean power systems. The similarity analysis can use a wider group.



## Rules (the data contract)

- Long (tidy) format: a new indicator adds rows, never columns.
- A missing value has no row. It is never written as 0.
- Electricity in GWh, capacity in MW, emissions in MtCO2 (MtCO2e for CO2-equivalent), temperature in degC, precipitation in mm.
- `quality_flag`: provisional = latest period of the source release (may be revised).
- One source per indicator. Provenance on every row (`source_id`, `source_url`, `retrieved_at`).
- Country key: ISO3 code, never country names.

## Quality control

- Automated validation of every file (100+ checks, results in `data/metadata/validation_report.json`).
- Coverage reports per dataset: `coverage_report.csv`, `countries_coverage_report.csv`, `countries_coverage_matrix_2018_2022.csv`, `solar_wind_coverage_report.csv`.
- Data dictionary (`data_dictionary_indicators.csv`, `data_dictionary_columns.csv`), source catalog (`source_catalog.json`) and a snapshot manifest with file checksums (`snapshot_manifest.json`).
- Independent cross-check of installed capacity: `capacity_reconciliation.csv` (capacity factors by technology and year, from `electricity_mix`) and `irena_vs_ember.csv` (IRENA electricity statistics, ELECSTAT 2026_H2, compared with Ember).

## countries_energy: indicators

Tunisia + 12 comparison countries (DZA, EGY, LBY, MAR, JOR, TUR, AZE, MDA, ITA, ESP, THA, MEX), years 2000-2025. Join key: ISO3 country. One source per indicator:

| Indicator | Unit | Source |
|---|---|---|
| gdp_per_capita_constant_usd | constant_USD | worldbank_wdi |
| industry_value_added_share_gdp | percent_of_GDP | worldbank_wdi |
| electricity_demand_per_capita | kWh_per_person | ember_yearly |
| gas_share_electricity | percent_of_generation | ember_yearly |
| renewables_share_electricity | percent_of_generation | ember_yearly |
| solar_share_electricity | percent_of_generation | ember_yearly |
| wind_share_electricity | percent_of_generation | ember_yearly |
| power_co2_intensity | gCO2_per_kWh | ember_yearly |
| net_electricity_imports_share_demand | percent_of_demand | ember_yearly |
| primary_energy_per_capita | kWh_per_person | owid_energy |

Notes: renewables share is a share of ELECTRICITY (not of total energy) and excludes nuclear. GDP per capita is in constant US$ (not PPP). Solar and wind shares are subsets of the renewables share. Net imports share is derived from Ember. The benchmark window 2018-2022 is complete for all countries and indicators (see `countries_coverage_matrix_2018_2022.csv`).

## Installed capacity vs generation

Installed capacity (`electricity_mix.csv`, from Ember) was cross-checked against IRENA electricity statistics (see `data/metadata/irena_vs_ember.csv`). Recent capacity agrees within about 1% for solar and gas; the 2-6% gaps for wind and hydro come from Ember rounding to 10 MW; gas capacity differs by one year in timing around 2020. IRENA lists about 660 MW of oil capacity. The gap between IRENA's non-renewable total (6,072 MW) and Ember's fossil total (5,450 MW) in 2025 is 622 MW.

Solar generation is the open issue. Installed solar capacity grew from about 200 MW (2022) to about 890 MW (2025), but reported generation stayed low (Ember: 0.56 TWh in 2025; IRENA: 0.61 TWh in 2024). Plants of this size should produce roughly two to three times more: the implied capacity factor is only 0.08-0.11, against 0.20-0.27 expected for solar in Tunisia. Off-grid solar is only about 9 MW, so it does not explain the gap. Ember and IRENA agree for 2021-2024, so the low figure is not an error specific to Ember (for 2018-2019 they differ: IRENA's solar generation is about twice Ember's). Possible causes: new plants commissioned late in the period, or generation not captured in national statistics. To be cross-checked against STEG and ANME reports. Until then, solar capacity factors must not be estimated from 2023-2025 data. Year-by-year figures: `data/metadata/capacity_reconciliation.csv`.

## Known limitations

- `weather_tunisia.csv`: the source file's provenance is not documented; units were confirmed by the project, not by the file. Coordinates are governorate capitals (approximate, ~0.05 degree). The last days of the file may be provisional.
- NASA POWER: the model grid is coarse (~0.5 degree), so only 13 distinct series exist for 24 governorates (nearby ones share a grid cell). Values are model-based resource indications, not site measurements. All-sky solar irradiance starts in January 1984; temperature and wind start in January 1981. The 864 missing rows (24 locations x 36 months) are intentionally absent, never filled with zeros.
- The latest period of each Ember series is provisional and may be revised.
- No cost data and no hourly load curve are included yet, so scenarios built on these datasets are illustrative, not cost optimisations.
- Planned additions: official targets, peak load and other figures from STEG, ONEM and ANME reports, each with document and page.

## Licences

- Ember and Our World in Data: CC BY 4.0 (attribution required).
- World Bank: terms to verify.
- NASA POWER: acknowledgement to verify.
- IRENA ELECSTAT: used only for the capacity cross-check (terms to verify).
- Weather file: licence unknown.

