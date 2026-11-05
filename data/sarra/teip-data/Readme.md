# TEIP - Tunisia Energy Intelligence Platform: data

Clean, documented datasets for the analysis, forecasting and anomaly detection of Tunisian electricity demand, and for the international comparison.

Last update: 5 November 2026. Ember data: release of 17 October 2026.

## How the project uses these data

| Group | Needs |
|---|---|
| **M1** Forecast and what-if | `master_monthly_tunisia` (only columns with `point_in_time_safe` = yes, calendar or scenario), `weather_tunisia`, `electricity_mix`, `energy_tunisia`, `macro_tunisia` |
| **M2** Anomalies | `master_monthly_tunisia`, `electricity_mix`, `energy_tunisia`, `events_calendar` (to EXPLAIN anomalies only). The detector must use the residuals of a model that has NO event variables. |
| **M3** International benchmark | `countries_energy`, `countries_reference`, `demand_monthly_countries`, `covid_stringency_monthly` |
| **M4** Optimisation | `electricity_mix` (capacity, generation), `energy_tunisia`, and the technology assumptions table (to be added) |
| **App / API** | All of the above, exposed through the API (`/countries`, `/compare`, `/metadata`) |
| **RAG** | Reads the documentation: this README, the data dictionaries and the source catalog |

## Datasets (`data/clean`)

| File | Content | Period | Main users |
|---|---|---|---|
| `countries_energy.csv` | International benchmark, 14 countries, long format with unit and source on every row | annual 2000-2025 | M3, App |
| `countries_reference.csv` | Benchmark countries (ISO3, name, group) and their status | - | M3, App |
| `demand_monthly_countries.csv` | Monthly electricity demand and power-mix indicators for countries with monthly Ember data | monthly 2020-01 to 2026-06 | M3, M2 |
| `electricity_mix.csv` | Tunisia generation, capacity and emissions by technology (Ember) | annual to 2025, monthly to 2026-06 | M1, M2, M4 |
| `energy_tunisia.csv` | Tunisia energy indicators: electricity totals (Ember), primary energy and CO2 (OWID), access and energy use (World Bank) | annual and monthly | M1, M2, M4, App |
| `macro_tunisia.csv` | Tunisia GDP, population and industry share (World Bank) | annual | M1, M2 |
| `weather_tunisia.csv` | Daily temperature and precipitation for 24 governorates (file provided by the team) | daily 2009 to 2026 | M1, M2 |
| `weather_locations.csv` | Governorate coordinates for the weather file | - | M1, M2 |
| `solar_wind_tunisia.csv` | Solar and wind series for Tunisia | monthly to 2024 | M1, M4 |
| `events_calendar.csv` | Events that move demand: global shocks, COVID phases, Ramadan, Eid (8 Muslim-majority countries) | 2000 to 2026 | M1, M2 (explanation), App |
| `covid_stringency_monthly.csv` | Monthly mean of the Oxford COVID-19 stringency index per country | monthly 2020-01 to 2022-12 | M1, M2, M3 |
| `master_monthly_tunisia.csv` | WIDE modelling table, one row per month: demand, lags, weather, calendar, events, economy | monthly 2020-01 to 2026-06 | M1, M2 |

## Metadata (`data/metadata`)

| File | Content |
|---|---|
| `data_dictionary_indicators.csv` | Every indicator: dataset, unit, definition, source, frequency |
| `data_dictionary_columns.csv` | Every column of every table |
| `master_monthly_tunisia_columns.csv` | Master columns with group, unit, source and point-in-time safety (yes / calendar / scenario / no) |
| `source_catalog.json` | Every source: publisher, URL, licence, downloaded files with sha256 |
| `snapshot_manifest.json` | Rows, columns, period, size and sha256 of each clean file |
| `validation_report.json` | Result of every validation gate (PASS / WARN / FAIL) |
| `coverage_report.csv` | First and last period per series for the Tunisia tables |
| `demand_monthly_coverage.csv` | Monthly coverage per country; flags countries whose demand equals generation |
| `countries_coverage_report.csv`, `countries_coverage_matrix_2018_2022.csv` | Coverage of the benchmark, used to choose the comparison window |
| `solar_wind_coverage_report.csv` | Coverage of the solar and wind series |
| `irena_vs_ember.csv`, `capacity_reconciliation.csv` | Cross-check of installed capacity against IRENA |

## Rules (the data contract)

- **Long format**: one row per country, period and indicator. A new indicator adds rows, never columns. The only exception is the modelling table `master_monthly_tunisia`, which is wide on purpose.
- **Country key**: ISO3 code (`TUN`, `DZA`, ...).
- **Missing = no row.** A missing value is never written as 0 and never interpolated.
- **One source per indicator.** Provenance on every row: `source_id`, `source_url`, `retrieved_at`.
- **Units never change** once published (see `data_dictionary_indicators.csv`): electricity in GWh for Tunisia and TWh for the benchmark, capacity in MW, emissions in MtCO2, temperature in degC.
- **`quality_flag`**: `observed`, or `provisional` for the latest period of a source release (it may be revised).
- **Fixed windows**: annual benchmark 2000-2025 (a partial year never enters the annual table); monthly 2020-01 to 2026-06. The comparison window of an analysis is chosen from the coverage tables.
- **Raw downloads** are kept in `data/raw` (ignored by git). Every clean file can be rebuilt by its script.

## Sources and licences

| source_id | Source | Licence |
|---|---|---|
| `ember_yearly`, `ember_monthly` | Ember electricity data (generation, capacity, demand, emissions) | CC BY 4.0 |
| `owid_energy`, `owid_co2` | Our World in Data (primary energy, CO2, population) | CC BY 4.0 |
| `worldbank_wdi` | World Bank World Development Indicators | to verify |
| `oxcgrt` | Oxford COVID-19 Government Response Tracker (stringency index) | CC BY 4.0, to verify |
| `weather_daily_slim` | Weather file provided by the team | unknown |
| `teip_derived` | Indicators derived by TEIP from the sources above | follows the sources |

Attribution is required for CC BY sources. Licences marked "to verify" must be confirmed before any public release.

## Rebuild order

1. `teip_build_tunisia_v11.py`: Tunisia datasets (default mode refreshes only the Ember-dependent files)
2. `teip_build_countries_v15.py`: `countries_energy` and `countries_reference`
3. `teip_build_demand_monthly.py`: `demand_monthly_countries`
4. `teip_build_events_calendar.py`: `events_calendar` and `covid_stringency_monthly`
5. `teip_build_master_monthly_tunisia.py`: `master_monthly_tunisia` (needs steps 1 to 4)

## Known limitations

- **Tunisia monthly demand equals generation.** Ember publishes no monthly net imports for Tunisia, so the generation + imports balance can only be checked annually (see `demand_monthly_coverage.csv`, column `demand_equals_generation`).
- **Provisional months**: 2026-06, and the latest period of any Ember release, can still be revised. Do not use them as the final test set without saying so.
- **COVID stringency** is observed until 2022-12. After that it is set to 0 and flagged (`covid_stringency_imputed` = 1 in the master table).
- **Islamic dates** (Ramadan, Eid) come from the Umm al-Qura calendar: +-1 day compared with moon sighting. Public holidays come from the `holidays` library with estimated Islamic dates, so working days can differ by one day in some months.
- **Weather**: file provided by the team (openmeteo). Coordinates are governorate capitals (approximate). National means use equal weights over the 24 governorates, not population weights.
- **Oil and gas totals** are not in the benchmark: JODI coverage is not complete for all target countries, so no indicator was added.
- **Event variables** (`events_calendar`, `ctx_*` columns of the master) are contemporaneous: use them to explain, never to forecast.

### Installed capacity vs generation (open issue on solar)

Installed capacity (`electricity_mix.csv`, from Ember) was cross-checked against IRENA electricity statistics (ELECSTAT 2026_H2; see `data/metadata/irena_vs_ember.csv`). Recent capacity agrees within about 1% for solar and gas; the 2-6% gaps for wind and hydro come from Ember rounding to 10 MW; gas capacity differs by one year in timing around 2020. IRENA reports about 660 MW of oil capacity that Ember does not include (IRENA non-renewable total 6,072 MW vs Ember fossil 5,450 MW in 2025).

Solar generation is the open issue: solar capacity grew from about 200 MW (2022) to about 890 MW (2025) while generation stayed low (Ember 0.56 TWh in 2025; IRENA 0.61 TWh in 2024), an implied capacity factor of about 0.08-0.11 (expected 0.20-0.27). Off-grid solar is only about 9 MW, so it does not explain the gap, and both sources agree for 2021-2024, so it is not an Ember artifact (older years differ: in 2018-2019 IRENA solar generation is about twice Ember's). Possible causes: late commissioning of new plants, or generation not captured in national statistics. To be cross-checked against STEG/ANME reports. Do not calibrate solar capacity factors on 2023-2025. See `data/metadata/capacity_reconciliation.csv`.

## Usage

```python
import pandas as pd

energy = pd.read_csv("data/clean/energy_tunisia.csv", dtype={"period": str})
demand = energy[energy.indicator == "electricity_demand"].pivot(index="period", columns="frequency", values="value")

master = pd.read_csv("data/clean/master_monthly_tunisia.csv")            # wide modelling table
cols = pd.read_csv("data/metadata/master_monthly_tunisia_columns.csv")
safe = cols.loc[cols.point_in_time_safe != "no", "column"].tolist()       # columns allowed for forecasting
```

## Changelog

- **2026-11-05**: Ember release of 17 October 2026 integrated (`electricity_mix` and Ember part of `energy_tunisia`; monthly series extended to 2026-06). Added `demand_monthly_countries`, `events_calendar`, `covid_stringency_monthly` and `master_monthly_tunisia`. `countries_energy` extended with derived indicators (v1.5).
