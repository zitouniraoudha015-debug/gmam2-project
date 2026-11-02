<div align="center">

# Energy & Conditions Raw Dataset

**Raw, uncleaned energy, infrastructure, finance, environment and workforce data for 25 countries across North Africa, the Sahel and the Mediterranean.**

![python](https://img.shields.io/badge/python-3.10%2B-blue)
![countries](https://img.shields.io/badge/countries-25-informational)
![sources](https://img.shields.io/badge/sources-48%20registered-informational)
![tests](https://img.shields.io/badge/offline%20tests-17%20passing-brightgreen)
![data](https://img.shields.io/badge/data-raw%20%7C%20uncleaned-orange)

[Results](#results-what-has-been-extracted) · [Data catalog](#data-catalog) · [Repository structure](#repository-structure) · [Quick start](#quick-start) · [Limits](#limits-and-known-gaps)

</div>

---

## Overview

A reproducible scraping kit and the raw data it produces. Every number in `data/` is exactly as the publisher released it. Each row carries `source_url` and `scraped_at`, every HTTP request is logged with a SHA-256 hash, and every original response is kept in `raw/`.

> **Raw means raw.** Nothing is cleaned, converted, imputed, renamed to a common schema or deduplicated. Missing values stay empty and original units stay as published. Cleaning is a separate, later step.

| | |
|---|---|
| **Countries** | 25: Algeria, Morocco, Libya, Egypt, Tunisia · Chad, Mali, Mauritania, Niger, Senegal, Burkina Faso, Nigeria, Ghana, Côte d'Ivoire, Guinea · Italy, Spain, France, Portugal, Greece, Malta, Cyprus, Türkiye, Lebanon, Jordan |
| **Themes** | Electricity · gas and oil · infrastructure · fuels and transport · finance · governance · environment · renewable potential · human resources |
| **Sources** | 19 automated (APIs and files), 11 page-scrape targets, 17 manual downloads, 1 template. Full registry: [`config/sources.csv`](config/sources.csv) |
| **Extracted so far** | **3 datasets, 11,825 rows** (see below). The other sources are built and tested offline, and are waiting for a live run. |

```mermaid
flowchart LR
    A["config/ CSVs<br/>countries, indicators, URLs"] --> B["scrape.py and extra_sources.py"]
    B -->|"API, file or page"| C[("raw/<br/>untouched responses")]
    B --> D["data/*.csv<br/>raw rows + provenance"]
    B --> E["logs/request_log.csv"]
    C --> F["export step<br/>pages and manual files to CSV"]
    F --> D
    D --> G["data/MANIFEST.csv<br/>rows and SHA-256"]
```

---

## Results: what has been extracted

Status legend: ✅ extracted live · 🟡 built and tested offline, not yet run live · 🔵 page scrape via Firecrawl · ⚪ manual download

### ✅ Extracted datasets

| File | Source | Rows | Columns | Coverage |
|---|---|---:|---:|---|
| [`data/owid_energy_raw.csv`](data/owid_energy_raw.csv) | Our World in Data energy dataset (Energy Institute, Ember, EIA) | 2,367 | 130 + 2 | 25 countries, 1900–2025 |
| [`data/owid_co2_raw.csv`](data/owid_co2_raw.csv) | Our World in Data CO₂ and greenhouse gas dataset | 5,037 | 79 + 2 | 25 countries, 1750–2024 |
| [`data/download_wri_gppd_raw.csv`](data/download_wri_gppd_raw.csv) | WRI Global Power Plant Database (plant level, last updated around 2021) | 4,421 | 39 + 3 | 23 countries, 4,421 plants |

`+ 2` and `+ 3` are the provenance columns the scraper adds. The two OWID files hold each country's full history, because OWID is downloaded whole and filtered by country only.

### Coverage by country

Energy fill is the share of non-empty cells in the OWID energy columns. Listed capacity is the plain sum of `capacity_mw` in the plant file.

| Country | ISO3 | Region | OWID energy: years (rows) | OWID CO₂: years | Plants listed | Listed capacity (MW) | Energy fill |
|---|---|---|---|---|---:|---:|---:|
| Algeria | `DZA` | North Africa | 1900–2024 (125) | 1850–2024 | 59 | 15,874 | 44% |
| Morocco | `MAR` | North Africa | 1900–2025 (126) | 1850–2024 | 45 | 8,698 | 44% |
| Libya | `LBY` | North Africa | 1900–2024 (125) | 1850–2024 | 12 | 6,231 | 19% |
| Egypt | `EGY` | North Africa | 1900–2025 (126) | 1850–2024 | 62 | 34,184 | 43% |
| Chad | `TCD` | Central Africa | 1965–2024 (60) | 1850–2024 | none listed | – | 29% |
| Mali | `MLI` | West Africa | 1980–2024 (45) | 1850–2024 | 4 | 312 | 32% |
| Mauritania | `MRT` | West Africa | 1980–2024 (45) | 1750–2024 | 7 | 316 | 32% |
| Italy | `ITA` | Southern Europe | 1900–2025 (126) | 1850–2024 | 396 | 73,095 | 47% |
| Spain | `ESP` | Southern Europe | 1900–2025 (126) | 1830–2024 | 829 | 79,035 | 47% |
| France | `FRA` | Western Europe | 1900–2025 (126) | 1802–2024 | 2,155 | 110,616 | 47% |
| Tunisia | `TUN` | North Africa | 1900–2025 (126) | 1750–2024 | 27 | 5,052 | 21% |
| Niger | `NER` | West Africa | 1900–2024 (125) | 1850–2024 | 7 | 167 | 14% |
| Senegal | `SEN` | West Africa | 1980–2024 (45) | 1850–2024 | 10 | 696 | 32% |
| Portugal | `PRT` | Southern Europe | 1900–2025 (126) | 1850–2024 | 469 | 14,745 | 42% |
| Greece | `GRC` | Southern Europe | 1900–2025 (126) | 1850–2024 | 90 | 14,659 | 46% |
| Malta | `MLT` | Southern Europe | 1980–2025 (46) | 1850–2024 | none listed | – | 39% |
| Cyprus | `CYP` | Eastern Mediterranean | 1965–2025 (61) | 1750–2024 | 3 | 1,468 | 77% |
| Türkiye | `TUR` | Eastern Mediterranean | 1900–2025 (126) | 1850–2024 | 163 | 51,445 | 46% |
| Lebanon | `LBN` | Eastern Mediterranean | 1980–2024 (45) | 1850–2024 | 7 | 2,070 | 32% |
| Jordan | `JOR` | Eastern Mediterranean | 1980–2024 (45) | 1850–2024 | 33 | 4,704 | 33% |
| Burkina Faso | `BFA` | West Africa | 1980–2024 (45) | 1850–2024 | 7 | 229 | 32% |
| Nigeria | `NGA` | West Africa | 1900–2025 (126) | 1850–2024 | 13 | 6,260 | 21% |
| Ghana | `GHA` | West Africa | 1900–2024 (125) | 1750–2024 | 6 | 2,108 | 14% |
| Côte d'Ivoire | `CIV` | West Africa | 1900–2024 (125) | 1750–2024 | 8 | 1,203 | 14% |
| Guinea | `GIN` | West Africa | 1980–2024 (45) | 1750–2024 | 9 | 510 | 32% |

Chad and Malta have no plants in the WRI database. Ghana, Niger and Côte d'Ivoire are the sparsest in the energy file (14% of cells filled), then Libya (19%) and Tunisia and Nigeria (21%).

### Power plants by fuel (WRI)

| Fuel | Plants | Listed capacity (MW) |
|---|---:|---:|
| Solar | 1,548 | 16,058 |
| Wind | 1,323 | 27,982 |
| Hydro | 832 | 78,181 |
| Gas | 281 | 164,082 |
| Biomass | 168 | 1,266 |
| Oil | 88 | 24,396 |
| Coal | 65 | 48,923 |
| Geothermal | 47 | 1,370 |
| Waste | 40 | 544 |
| Nuclear | 24 | 70,250 |
| Other / wave and tidal | 5 | 625 |

---

## Data catalog

Every source the kit can pull, what it returns and where it lands. Rows and years for the 🟡 sources appear in `data/MANIFEST.csv` after you run them.

| Status | Source | What you get | Granularity | Output file(s) in `data/` | Key |
|:-:|---|---|---|---|:-:|
| 🟡 | **World Bank** WDI, WGI, HCI | 71 indicators: electricity, energy mix, fuel prices, GDP, FDI, governance, CO₂, water, labour, education | annual, all 25 | `worldbank_raw.csv` | no |
| 🟡 | **Eurostat** | 13 datasets: energy balances, electricity, gas, prices, car fleet, GHG, GDP, labour | annual, semi-annual; EU members + Türkiye | `eurostat_<dataset>_raw.csv` | no |
| ✅ | **Our World in Data** energy | electricity, primary energy, fuels | annual, all 25 | `owid_energy_raw.csv` | no |
| ✅ | **Our World in Data** CO₂ | CO₂ and GHG by fuel and per capita | annual, all 25 | `owid_co2_raw.csv` | no |
| ✅ | **WRI Global Power Plants** | plant capacity, fuel, location, owner | plant level | `download_wri_gppd_raw.csv` | no |
| 🟡 | **US EIA International** | production, consumption, trade by product | annual, all 25 | `eia_international_raw.csv` | yes |
| 🟡 | **IMF DataMapper** | GDP, inflation, debt, fiscal balance, unemployment, forecasts | annual, 10 indicators | `imf_datamapper_raw.csv` | no |
| 🟡 | **ILOSTAT** | employment by occupation and sector, labour force, unemployment | annual | `ilostat_raw.csv` | no |
| 🟡 | **NASA POWER** | solar irradiance, wind speed, temperature | monthly and climatology, 46 points | `nasa_power_monthly_raw.csv`, `nasa_power_climatology_raw.csv` | no |
| 🟡 | **Ember API** | generation, demand, power-sector emissions, carbon intensity | annual | `ember_<dataset>_yearly_raw.csv` | yes |
| 🟡 | **UN Comtrade** | fuel imports and exports (HS 27, 2701, 2709, 2710, 2711, 2716) | annual | `comtrade_raw.csv` | optional |
| 🟡 | **UNESCO UIS** | tertiary enrolment, education spending, literacy | annual | `unesco_uis_raw.csv` | no |
| 🟡 | **GIE AGSI+ and ALSI** | gas storage, LNG terminals | daily; EU members + Türkiye | `gie_agsi_raw.csv`, `gie_alsi_raw.csv` | yes |
| 🟡 | **ENTSO-E** | installed generation capacity by type | annual, 8 bidding zones | `entsoe_installed_capacity_raw.csv` | yes |
| 🟡 | **ENTSOG** | gas interconnections (incl. North Africa links), physical flows | static and monthly | `entsog_interconnections_raw.csv`, `entsog_aggregated_flows_raw.csv` | no |
| 🟡 | **REE REData** | Spain electricity balance, generation structure, demand | monthly | `ree_redata_raw.csv` | no |
| 🟡 | **OpenStreetMap (Overpass)** | power plants (points), counts of substations, generators, lines, pipelines | point and count | `overpass_power_plants_raw.csv`, `overpass_feature_counts_raw.csv` | no |
| 🟡 | **ODRE registry** (France) | installed generation capacity by sector | registry | `download_odre_registre_raw.csv` | no |
| 🔵 | **Firecrawl pages** (216 targets) | operator, regulator, statistics-office and country-profile pages | page | `firecrawl_pages_raw.csv`, `firecrawl_text_raw.csv`, `firecrawl_tables_raw.csv` | yes |
| ⚪ | **Manual downloads** (17 sources) | Global Energy Monitor, RISE, Climatescope, ND-GAIN, AQUASTAT, EDGAR and others | varies | `manual_<file>_raw.csv` after `export` | no |

**Coverage is uneven by design.** Eurostat, GIE, ENTSO-E, ENTSOG and REE cover Europe only. The African and Levant countries rely on the World Bank, OWID, EIA, Ember, IMF, ILOSTAT, Comtrade, NASA POWER and OpenStreetMap.

<details>
<summary><b>How each source is extracted</b></summary>

| Method | Sources | What the scraper does |
|---|---|---|
| **API** | World Bank, Eurostat, EIA, IMF, ILOSTAT, NASA POWER, Ember, Comtrade, UNESCO, GIE, ENTSO-E, ENTSOG, REE, Overpass | Builds the documented request, splits big requests by country or year, follows pagination, parses JSON, XML or CSV, saves the original response, flattens to one row per observation. |
| **File download** | Our World in Data, WRI, ODRE | Downloads the whole file untouched, then keeps only the rows for your countries with all original columns. |
| **Page scrape** | Firecrawl targets | Sends each URL to Firecrawl, saves markdown, raw HTML and JSON, checks `robots.txt` first. |
| **Export to CSV** | Firecrawl pages, `raw/manual/` | Writes one row per text line and per table cell from saved pages (HTML tables, or markdown tables for PDFs), and converts Excel sheets and CSVs you downloaded by hand. Only whitespace inside cells is collapsed, and blank lines and empty cells are skipped. |

Retries use exponential backoff on HTTP 429 and 5xx. Failures never stop a run: they are logged and the scraper moves on.

</details>

---

## Repository structure

```
.
├── scrape.py                core scraper and command line interface
├── extra_sources.py         12 additional sources (IMF, ILOSTAT, NASA POWER, Ember, ...)
├── requirements.txt         requests (+ openpyxl for manual Excel files)
├── .env.example             template for API keys (copy to .env, never commit it)
├── .gitignore
├── README.md
├── config/                  what to scrape (edit these, not the code)
├── tests/                   offline tests
├── data/                    OUTPUT: raw CSV results
├── raw/                     OUTPUT: untouched responses and files
└── logs/                    OUTPUT: audit trail of every request
```

### `config/`: what to scrape

| File | Contains |
|---|---|
| `countries.csv` | the 25 countries: ISO2, ISO3, UN M49 code, Eurostat code, per-site slugs |
| `indicators_worldbank.csv` | 71 World Bank indicators grouped by theme |
| `eurostat_datasets.csv` | 13 Eurostat datasets with chunking and filters |
| `imf_indicators.csv` | 10 IMF WEO indicators |
| `ilostat_indicators.csv` | ILOSTAT indicator prefixes to keep (blank keeps all) |
| `ember_datasets.csv` | Ember datasets and resolution |
| `comtrade_commodities.csv` | HS fuel codes |
| `unesco_indicators.csv` | UNESCO UIS indicator IDs (unverified, check them) |
| `ree_widgets.csv` | REE REData widgets |
| `entsoe_domains.csv` | ENTSO-E bidding-zone codes |
| `nasa_power_points.csv` | 46 sample points: capitals plus solar and wind sites |
| `direct_downloads.csv` | plain file downloads (WRI, ODRE, EU Oil Bulletin template) |
| `firecrawl_targets.csv` | 216 page targets with an enabled flag |
| `sources.csv` | the registry of all 48 sources: URL, licence, frequency, key, status |

### `tests/`: offline tests

| File | Covers |
|---|---|
| `test_extra_sources.py` | parsers for IMF, ILOSTAT, NASA POWER, Ember, Comtrade, UNESCO, GIE (with pagination), ENTSO-E (XML), ENTSOG, REE, Overpass and the download runner |
| `test_export.py` | HTML and markdown table extraction, nested tables, Excel conversion, re-run behaviour |

17 tests, all passing: `python -m unittest discover -s tests -v`. They use fake responses shaped like each API's documented format. They prove the parsers work, not that the live APIs are unchanged.

### `data/`: raw CSV results

One CSV per source (see the [catalog](#data-catalog)), all with `source_url` and `scraped_at`, plus:

| File | Contains |
|---|---|
| `MANIFEST.csv` | audit manifest for each output file: row count, file size, SHA-256, generation time |
| `eia_international_raw.csv` | US EIA international observations by period, product, activity, country/region and unit/value |
| `ember_electricity-generation_yearly_raw.csv` | Ember yearly electricity generation by country, year and generation series (TWh and share) |
| `ember_electricity-demand_yearly_raw.csv` | Ember yearly electricity demand by country and year (TWh and per-capita kWh) |
| `ember_power-sector-emissions_yearly_raw.csv` | Ember yearly power-sector emissions by country, year and series (MtCO2 and share) |
| `ember_carbon-intensity_yearly_raw.csv` | Ember yearly grid carbon intensity by country and year (gCO2/kWh) |
| `eurostat_nrg_bal_c_raw.csv` | Eurostat complete energy balance observations by balance item, product (`siec`), country and time |
| `eurostat_nrg_cb_e_raw.csv` | Eurostat energy commodity balance observations for electricity-related balances |
| `eurostat_nrg_cb_gas_raw.csv` | Eurostat energy commodity balance observations for gas-related balances |
| `eurostat_nrg_ind_ren_raw.csv` | Eurostat renewables indicators (`nrg_ind_ren`) by balance item, country and time |
| `eurostat_nrg_pc_202_raw.csv` | Eurostat household consumer prices for electricity (including taxes), with product, tax and currency dimensions |
| `eurostat_nrg_pc_203_raw.csv` | Eurostat household consumer prices for gas (including taxes), with product, tax and currency dimensions |
| `eurostat_nrg_pc_204_raw.csv` | Eurostat non-household consumer prices for electricity, with product, tax and currency dimensions |
| `eurostat_nrg_pc_205_raw.csv` | Eurostat non-household consumer prices for gas, with product, tax and currency dimensions |
| `eurostat_env_air_gge_raw.csv` | Eurostat greenhouse-gas emissions (`env_air_gge`) by pollutant/source category, unit, country and time |
| `eurostat_nama_10_gdp_raw.csv` | Eurostat GDP and national-accounts observations (`nama_10_gdp`) by item, unit, country and time |
| `eurostat_edat_lfse_03_raw.csv` | Eurostat labour-force/education observations (`edat_lfse_03`) by sex, age, ISCED level, country and time |
| `eurostat_road_eqs_carpda_raw.csv` | Eurostat passenger-car stock (`road_eqs_carpda`) by fuel/energy type, legal form, country and time |
| `eurostat_une_rt_a_raw.csv` | Eurostat unemployment-rate observations (`une_rt_a`) by age, sex, unit, country and time |
| `firecrawl_pages_raw.csv` | scraped page inventory: target and final URL, HTTP status, title, saved file paths, hashes/sizes and errors |
| `firecrawl_text_raw.csv` | extracted text lines from saved Firecrawl pages (one row per line) |
| `firecrawl_tables_raw.csv` | extracted table cells from saved Firecrawl pages (one row per cell with row/column index and header flag) |
| `ilostat_raw.csv` | ILOSTAT labour observations by indicator, classification dimensions, sex, area, year and value/status |
| `imf_datamapper_raw.csv` | IMF DataMapper series by theme, ISO3, indicator, year, value and unit metadata |
| `nasa_power_monthly_raw.csv` | NASA POWER monthly climate/renewable-resource values by sampled point, parameter and period |
| `nasa_power_climatology_raw.csv` | NASA POWER climatology (long-term normals) by sampled point, parameter and period |
| `owid_energy_raw.csv` | OWID energy panel by country-year: energy production/consumption, electricity mix, fuels and per-capita/intensity fields |
| `owid_co2_raw.csv` | OWID emissions panel by country-year: CO2/GHG totals, fuel components, per-capita/intensity and temperature-impact fields |
| `unesco_uis_raw.csv` | UNESCO UIS observations by indicator ID, geography, year, value and qualifier/magnitude metadata |
| `worldbank_raw.csv` | World Bank indicator observations by theme, country, indicator, year, value, unit and observation status |

#### Column dictionary (quick reference)

Most files follow the same pattern:
- **entity columns**: country, indicator, product, series, point, etc.
- **time column(s)**: `year`, `date`, `time` or `period`
- **value column(s)**: `value` or metric-specific numeric fields
- **provenance columns**: `source_url`, `scraped_at` (except `MANIFEST.csv`)

| Group | Main columns you will use first |
|---|---|
| **Manifest** (`MANIFEST.csv`) | `file`, `rows`, `bytes`, `sha256`, `generated_at` |
| **EIA** (`eia_international_raw.csv`) | `period`, `productId`/`productName`, `activityId`/`activityName`, `countryRegionId`, `unitName`, `value`, `country_iso3` |
| **Ember** (`ember_*_yearly_raw.csv`) | `entity`, `entity_code`, `date`, metric columns (`generation_twh`, `demand_twh`, `emissions_mtco2`, `emissions_intensity_gco2_per_kwh`), optional share fields |
| **Eurostat** (`eurostat_*_raw.csv`) | dimension codes + labels (for example `nrg_bal`, `siec`, `unit`, `geo`, `time`), then `value`, `flag`, plus `dataset` and `theme` |
| **Firecrawl pages** (`firecrawl_pages_raw.csv`) | `country_iso3`, `publisher`, `target_url`, `final_url`, `http_status`, `title`, `markdown_file`, `html_file`, `markdown_bytes`, `markdown_sha256`, `error` |
| **Firecrawl text** (`firecrawl_text_raw.csv`) | `country_iso3`, `publisher`, `target_url`, `line_no`, `text` |
| **Firecrawl tables** (`firecrawl_tables_raw.csv`) | `country_iso3`, `publisher`, `target_url`, `table_index`, `row_index`, `col_index`, `is_header`, `cell_text` |
| **ILOSTAT** (`ilostat_raw.csv`) | `ref_area`, `indicator`, `sex`, `classif1`, `classif2`, `time`, `obs_value`, `obs_status` |
| **IMF** (`imf_datamapper_raw.csv`) | `theme`, `country_iso3`, `indicator_id`, `indicator_label`, `dataset`, `unit`, `year`, `value` |
| **NASA POWER** (`nasa_power_monthly_raw.csv`, `nasa_power_climatology_raw.csv`) | `country_iso3`, `point_label`, `lat`, `lon`, `parameter`, `units`, `period`, `value` |
| **OWID energy** (`owid_energy_raw.csv`) | `country`, `iso_code`, `year`, then wide energy metrics (consumption/production/mix/share/per-capita) |
| **OWID CO2** (`owid_co2_raw.csv`) | `country`, `iso_code`, `year`, then wide emissions metrics (totals, fuel split, per-capita/per-GDP, cumulative, temperature-change proxies) |
| **UNESCO UIS** (`unesco_uis_raw.csv`) | `indicatorId`, `geoUnit`, `year`, `value`, `magnitude`, `qualifier` |
| **World Bank** (`worldbank_raw.csv`) | `theme`, `country_iso3`, `country_wb_id`, `indicator_id`, `indicator_name`, `year`, `value`, `unit`, `obs_status`, `decimal` |

This repository ships the three extracted datasets. The folder fills as you run the other sources.

### `raw/`: untouched originals

The exact bytes each source returned, one subfolder per source:

| Subfolder | Contains |
|---|---|
| `worldbank/`, `eurostat/`, `eia/`, `imf/`, `ilostat/`, `nasa_power/`, `ember/`, `comtrade/`, `unesco/`, `gie_agsi/`, `gie_alsi/`, `entsog/`, `ree/`, `overpass/` | JSON responses, one file per request |
| `entsoe/` | XML responses |
| `owid/`, `downloads/` | the full, unfiltered source files |
| `firecrawl/` | saved pages: `.md`, `.html` and `.json` per page |
| `manual/` | files you download by hand (Excel, CSV) before running `export` |

Not committed to git: it is large. Share it as a GitHub Release zip instead.

### `logs/`

| File | Contains |
|---|---|
| `request_log.csv` | every HTTP request: time, source, method, URL (keys redacted), status, bytes, SHA-256, error note |

---

## Quick start

```bash
git clone <this-repo> && cd <this-repo>
python -m venv .venv && source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                     # add your keys

# 1) smoke test on two countries, then read the log
python scrape.py worldbank imf nasa_power owid --countries DZA,FRA --start 2020 --end 2023
cat logs/request_log.csv

# 2) full run, 2010 to 2026
python scrape.py all --start 2010 --end 2026
```

Run one source at a time with its name: `worldbank eurostat owid eia firecrawl imf ilostat nasa_power ember comtrade unesco gie entsoe entsog ree overpass downloads export`. Options: `--countries DZA,MAR`, `--delay 0.3`, `--force`, `--gie-delay 3`, `--overpass-delay 5`.

**API keys** (all free; a source without its key is skipped with a message)

| Variable | Needed for | Get it at |
|---|---|---|
| `FIRECRAWL_API_KEY` | page scraping | firecrawl.dev |
| `EIA_API_KEY` | US EIA | eia.gov/opendata |
| `EMBER_API_KEY` | Ember | ember-energy.org/data/api |
| `ENTSOE_API_KEY` | ENTSO-E | transparency.entsoe.eu |
| `GIE_API_KEY` | GIE AGSI+ and ALSI | agsi.gie.eu |
| `COMTRADE_API_KEY` | Comtrade (optional; without it the free preview is capped at 500 rows per request) | comtradedeveloper.un.org |

---

## Limits and known gaps

- **Only 3 datasets are extracted live so far.** The other sources were checked against each API's public documentation and tested offline, but the build environment could not reach their hosts. Smoke-test first and read `logs/request_log.csv`.
- **Unverified identifiers:** Eurostat filter codes, UNESCO indicator IDs, the ODRE dataset id, ENTSO-E codes for Malta, Cyprus and Türkiye, and the slugs and URLs in `firecrawl_targets.csv`. Failures show up in the log and the page inventory.
- **Sparse countries:** Chad, Mali, Niger, Burkina Faso, Guinea, Libya and Lebanon have many empty years. The raw files show this on purpose.
- **Not comparable yet:** units, definitions and base years differ across sources (KTOE vs kWh vs TWh, constant vs current USD). Normalising is the cleaning step.
- **NASA POWER** is point sampling at about 0.5° resolution, not a national potential map. **OpenStreetMap** completeness varies a lot (Europe far more than the Sahel).
- **GIE** is rate limited: raise `--gie-delay` if you see HTTP 429. **IMF** sometimes rejects automated clients with 403, and the kit does not disguise its user agent.
- **Not converted automatically:** `.xls`, `.pdf` and `.zip` files in `raw/manual/`.
- Overlap between OWID, EIA, Ember and the World Bank is kept on purpose so you can cross-check.

---

## Licences and ethics

- Each source has its own terms. Most open-data portals use CC BY 4.0, but the IEA, GlobalPetrolPrices and some national sites restrict redistribution, and OpenStreetMap is ODbL (share-alike). Check each licence before republishing data.
- `robots.txt` is respected by default. Use `--ignore-robots` only with permission.
- Keep keys in `.env`. If one is ever committed, revoke it.
- Cite the original publisher of each dataset, not this repository.

## Extending

| To add | Edit |
|---|---|
| a country | `config/countries.csv` (+ `nasa_power_points.csv`, and `entsoe_domains.csv` for ENTSO-E members) |
| an indicator | `indicators_worldbank.csv`, `imf_indicators.csv`, `unesco_indicators.csv` or `ember_datasets.csv` |
| a page or PDF to scrape | `firecrawl_targets.csv` with `enabled=yes` |
| a plain file download | `direct_downloads.csv` |
| a new API | write `run_<name>(args)` in `extra_sources.py`, add it to `RUNNERS`, add a test, add a row to `sources.csv` |

## Reproducibility

Every response is stored under `raw/`, `logs/request_log.csv` records the URL, timestamp, status and SHA-256 of each one, and `data/MANIFEST.csv` hashes every output CSV. Re-running overwrites the CSVs in `data/` and appends to the log.
