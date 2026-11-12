# Data dictionary

## `data/processed/tunisia_energy_panel.csv` (26 rows, one per year 2000–2025)

| Column | Unit | Source | Notes |
|---|---|---|---|
| `year` | year | | Index, no gaps |
| `demand_gwh` | GWh | Ember | Electricity demand |
| `generation_gwh` | GWh | Ember | Domestic generation |
| `gen_gas_gwh` | GWh | Ember | Gas-fired generation |
| `renewables_gwh` | GWh | Ember | Wind + solar + hydro + bioenergy + other renewables |
| `gen_wind_gwh`, `gen_solar_gwh`, `gen_hydro_gwh` | GWh | Ember | Renewable generation by source |
| `gen_bio_other_gwh` | GWh | Ember | Bioenergy + other renewables (zero in every year) |
| `cap_gas_mw` | MW | Ember | Installed gas capacity |
| `co2_intensity_g_kwh` | g CO2/kWh | Ember | Power-sector carbon intensity |
| `population_m` | million | World Bank | |
| `gdp_bn_usd_2015` | billion US$ | World Bank | Constant 2015 prices |
| `steg_peak_mw` | MW | STEG annual reports | Annual maximum peak demand |

## `data/processed/kpis_annual.csv` (26 rows)

Columns: `import_dependence`, `gas_fleet_utilisation`, `load_factor`, `renewables_share` (all %), `electricity_intensity` (kWh per $1,000 GDP), `carbon_intensity` (g CO2/kWh). Formulas in [`kpi_definitions.md`](kpi_definitions.md).

## `data/processed/peers_carbon_intensity.csv` (13 rows)

`country_name`, `year` (latest available, 2024 or 2025), `value` (g CO2 per kWh, Ember). Tunisia and its 12 comparators; sorted lowest first.

## `data/processed/kpi_summary.json`

For each KPI: id, name, unit, decimals, polarity (`better`), formula, question, reading, why, first/latest/five-years-ago values, total and 5-year change, the chart type, and the full `values` array. An `extras` block carries the series for the non-line charts: GDP and demand path, renewable shares by source, and the peer list. Read by the dashboard through `dashboard/data/kpis.js`.
