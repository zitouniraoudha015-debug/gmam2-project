# Existing Data Inventory (Step 1 — Read-Only Audit)

Status: Partial manual audit performed during scaffolding session (2026-12-03).
This document records what was inspected directly. It is NOT exhaustive of
every file in `data/` and `scripts/`. The `audit` CLI command (see
`TEI/src/cli.py`) is intended to eventually automate and extend this
inventory programmatically. Until that is implemented, treat unlisted files
as UNKNOWN, not absent.

Do not delete, move or modify any file referenced here. All paths are
relative to the repository root.

## 1. Repository conventions observed

- Python version in root `.venv`: 3.11.9.
- Root `README.md` (French) describes: `data/` for raw+processed data,
  `notebooks/` for EDA, `scripts/` for reusable code, `docs/` for
  documentation/reports.
- Components live under `scripts/`: `modele_M1/`, `M2/` (`fusion`, `M2_imen`,
  `STL_decomposition`, `z_robust`), `M3/`.
- Data contributions live under `data/<person>/...`, not per-component.
- Root `.gitignore` contents:
  ```
  __pycache__/
  *.py[cod]
  .venv/
  venv/
  raw/
  logs/
  .venv-1/
  ```
  Important: the pattern `raw/` matches **any** directory named `raw`
  anywhere in the repo, including `TEI/data/raw/`. This was verified with
  `git check-ignore -v TEI/data/raw/x.csv` → matched by `.gitignore:6:raw/`.
  Consequence: TEI's `data/raw/` is already excluded from Git by the existing
  root ignore rule. No change to the root `.gitignore` was made or is needed.
- No `.gitattributes` / Git LFS detected (`git lfs ls-files` unavailable /
  empty). Several large CSVs (20–47 MB) are already tracked in Git
  (`data/raoudha/weather_tunisia.csv`, `data/salim/.../eia_international_raw.csv`,
  `data/salim/.../eurostat_nrg_bal_c_raw.csv`,
  `data/sarra/teip-data/data/clean/weather_tunisia.csv`). This is a known
  pre-existing condition, not a convention to imitate. TEI will not add new
  large raw files to Git regardless.
- No `.env` file found at repo root. One example exists at
  `data/salim/nearby_countries_scraped_raw/.env.example` (same pattern TEI
  follows: placeholders only, no real secrets).
- Existing contract/validation style (not imported, only referenced as
  convention): `scripts/M2/M2_imen/src/export_contract.py` and
  `data_validation.py` use fields `run_id`, `dataset_version`,
  `model_version`, `status`, `status_reason` — TEI's `run_manifest.json`
  mirrors this spirit independently.

## 2. M1 — Electricity demand (forecast) exports

Location: `scripts/modele_M1/`

| File | Shape | Key columns (verified) | Coverage (verified) | Data type |
|---|---|---|---|---|
| `master_monthly_tunisia.csv` | 78 rows × 44 cols | `month` (YYYY-MM), `demand_gwh`, `demand_provisional`, `demand_lag1/2/12`, `demand_roll3`, weather (`temp_mean`, `cdd_18`, `cdd_24`, `hdd_18`, `precipitation_mm`, `heatwave_days`), calendar (`weekend_days`, `ramadan_share`, `eid_days`), `covid_stringency(_imputed)`, `population`, `gdp_pc_constant_usd`, `industry_share_gdp` (+ `_lag1y` variants) | 2020-01 → 2026-06, monthly | Mostly OBSERVED demand + DERIVED features; `demand_provisional` flags unconfirmed recent months |
| `forecast_monthly_tunisia.csv` | 6 × 12 | `actual_gwh`, `forecast_gwh`, `lower_80/upper_80`, `lower_95/upper_95`, `model`, `horizon`, `fold`, `run_id`, `status` | 2026-01 → 2026-06, monthly | PREDICTED |
| `oos_residuals_tunisia.csv` | 42 × 5 | `actual_gwh`, `expected_no_events_gwh`, `expected_with_events_gwh`, `run_id` | 2023-01 → 2026-06, monthly | DERIVED (model residuals) |
| `forecast_metrics.csv` | 4 × 8 | `model`, `MAE`, `MAPE`, `RMSE`, `MASE`, `R2`, `horizon`, `run_id` | n/a (no date axis) | DERIVED (model performance) |
| `feature_importance_model1.csv` | not row-profiled this session | — | — | UNKNOWN — needs follow-up audit |

Null counts: `master_monthly_tunisia.csv` has 18 null cells total, concentrated
in lag/annual-join columns at the start/end of the series (exact columns not
yet itemized — follow-up needed before relying on it for imputation logic).

**Duplicate detected:** `scripts/modele_M1/master_monthly_tunisia.csv` and
`data/sarra/teip-data/data/clean/master_monthly_tunisia.csv` have identical
shape and columns. Byte-for-byte hash equality was attempted but not cleanly
confirmed due to a terminal quoting issue in this session — treat as
**PROBABLE DUPLICATE, NOT CONFIRMED**. Follow-up: re-hash both files
non-interactively before the pipeline relies on either path exclusively.

## 3. M2 — Anomaly detection exports

Location: `scripts/M2/`

| File | Shape | Key columns | Coverage | Data type |
|---|---|---|---|---|
| `fusion/output/anomalies_finales_consommation.csv` | 258 × 31 | `date`, `final_score`, `final_status`, `if_*`, `stl_*`, `z_robust_*`, `warnings` | 2005-01 → 2026-06, monthly | DERIVED (ensemble anomaly flags on consumption) |
| `fusion/output/anomalies_finales_production.csv` | 225 × 31 | same schema as above | 2007-10 → 2026-06, monthly | DERIVED (ensemble anomaly flags on production) |
| `M2_imen/data/processed/consommation_monthly_clean.csv` | 207 × 7 | `date`, `conso_gwh_clean`, `data_flag`, `provenance_flag`, `data_note`, `source`, `raw_row` | 2005-01 → 2022-03, monthly | OBSERVED (cleaned historical consumption) — **candidate primary source for pre-2020 consumption** |
| `M2_imen/data/processed/production_monthly_clean.csv` | 225 × 7 | `date`, `production_gwh_clean`, `data_flag`, `provenance_flag`, `data_note`, `source`, `raw_row` | 2007-10 → 2026-06, monthly | OBSERVED, but null-count equals row count on the value column in one profiling pass — **UNCONFIRMED, needs re-check before use; do not assume this file is usable as-is** |
| `M2_imen/results/contract/anomalies_tunisia.csv` | 71 × 26 | `run_id`, `dataset_version`, `model_version`, `status`, `series`, `month`, `actual_gwh`, `expected_gwh`, `residual_gwh`, `severity`, `anomaly_type` | 2011-04 → 2022-03, monthly | DERIVED (contract-level anomaly export) |
| `STL_decomposition/input/cleaned/*.csv` (5 files: consumption/production monthly cleaned, combined, integrated) | not fully profiled | — | — | UNKNOWN — follow-up required; these look like additional cleaned candidates and must be reconciled against `M2_imen` outputs before TEI treats any one as authoritative |
| `M2_imen/data/external/production_final_INS.csv` vs `STL_decomposition/input/raw/production_final_INS.csv` | 20016 vs 14928 bytes | — | — | **Different sizes — NOT duplicates. Follow-up required to determine which is authoritative / whether they cover different periods** |

**IMPORTANT per user-confirmed decision:** consumption history precedence is
M1 master table (recent/engineered) first, then M2
`consommation_monthly_clean.csv` for backfill of earlier months. Overlap
months are kept from both sources during ingestion; a conflict is flagged in
integrated output if values differ by more than 0.5 GWh (confirmed
tolerance). M2 production file reliability is **unconfirmed** pending the
null-count follow-up above — the `m1_adapter`/`m2_adapter` must surface a
clear data-quality warning rather than silently trusting it.

## 4. M3 — International benchmark (not production optimization)

Location: `scripts/M3/`

M3 is an **international country benchmark** (14 countries, 2010–2024
window), not a Tunisia production-optimization model. Key files:

| File | Shape | Key columns | Notes |
|---|---|---|---|
| `country_benchmark.csv` | 512 × 18 | `run_id`, `dataset_version`, `model_version`, `country`, `indicator`, `unit`, `window_start/end`, `mean_window`, `trend_per_year`, `rank_high_to_low`, `diff_vs_tun` | Benchmark indicator panel |
| `livrables_data_clean/country_clusters.csv` | 14 × 22 | `country`, `group`, `silhouette_*`, `pc1`, `pc2` | Clustering results |
| `Country_References/country_references.csv` | not profiled | — | Evidence-backed reference countries |

**Decision (confirmed):** `m3_adapter.py` will expose benchmark datasets
as-is (clearly labeled DERIVED/benchmark, not Tunisia production) and will
return an explicit `MISSING` status for any request for Tunisia
production/optimization series, since M3 does not produce one. Do not
fabricate a mapping from benchmark indicators to Tunisia production.

**Duplicate detected:** `scripts/M3/country_benchmark.csv` appears
byte-identical in size/shape to
`data/sarra/teip-data/data/clean/country_benchmark.csv` — **PROBABLE
DUPLICATE, NOT CONFIRMED** (same caveat as M1 master table above).

## 5. Other external-factor sources already in repo (relevant to TEI acquisition)

These are NOT TEI outputs — they are pre-existing contributor data that TEI's
`acquisition/*` modules may eventually supersede or cross-check, never
silently overwrite:

- `data/dhia/openmeteo/` — weather/climate, monthly observations
  (`master/observations.csv`, 1.5M+ rows), daily datasets per variable
  (temperature, precipitation, CDD/HDD, etc.).
- `data/dhia/worldbank/` — economic/demographic/energy indicators, annual.
- `data/dhia/owid/` — Our World In Data electricity/energy/emissions, mixed
  frequency (mostly annual).
- `data/dhia/ember/` — Ember electricity generation/capacity/emissions,
  annual.
- `data/sarra/teip-data/data/clean/events_calendar.csv` — 714 events,
  1999-12-09 → 2026-05-27, columns include `event_type`,
  `expected_effect_on_demand`, `effect_basis`, `source_name`, `source_url`.
  This is the closest existing analogue to TEI's planned
  `events/historical_events.csv` and should be treated as a **candidate
  input to cross-check**, not duplicated or imported directly.
- `data/salim/nearby_countries_scraped_raw/` — scraped World Bank, IMF,
  ILOSTAT, Eurostat, NASA POWER, Ember, EIA, OWID data for comparator
  countries, with a `config/sources.csv` registry pattern and an
  `extra_sources.py` / `scrape.py` pair. TEI's shared fetch layer and source
  registry are inspired by this precedent but implemented independently
  inside `TEI/` with no code import.

## 6. Missing dependencies / unresolved items (explicit, not guessed)

- Confirmed byte-identity of duplicate candidates (M1 master table, M3
  country_benchmark) — **NOT YET CONFIRMED**, flagged above.
- Null/quality status of `M2_imen/data/processed/production_monthly_clean.csv`
  — **NOT YET CONFIRMED**.
- Reconciliation of `STL_decomposition/input/cleaned/*.csv` vs
  `M2_imen/data/processed/*.csv` vs `fusion/output/anomalies_finales_*.csv`
  — **NOT DONE**.
- Full column-level data dictionary for every dataset in `data/` — **NOT
  DONE**; this document only covers datasets directly relevant to
  electricity demand/production/benchmark discovery.
- Dataset licenses/terms — **UNKNOWN** for all locally held exports; TEI
  will not assert a license for data it does not own.

## 7. Reusable conventions adopted by TEI

- `run_id` / `dataset_version` / `model_version` / `status` fields in
  outputs (pattern from `M2_imen/src/export_contract.py`).
- Separate raw vs processed data folders (pattern from root README).
- Config-driven registries over hard-coded source lists (pattern from
  `data/salim/nearby_countries_scraped_raw/config/sources.csv`).

No code from M1/M2/M3 is imported by TEI. Only these structural/naming
conventions are followed.
