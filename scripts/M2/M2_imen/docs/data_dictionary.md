# Data dictionary — Model 2 outputs (Isolation Forest)

All contract files (`results/contract/`) are in long format, one row per observation, dates as `YYYY-MM`, units explicit,
English content. A value that cannot be computed is an **empty cell** (never 0); a missing month has **no row**.

## Common columns (every contract file)
| Column | Meaning |
|---|---|
| `run_id` | `m2if-<dataset_version>-s<main seed>`; identical in all files of one run |
| `dataset_version` | first 12 hex chars of the SHA-256 of the two raw files in `data/external/` |
| `model_version` | `m2-isolation-forest-v1.1.0` |
| `status` | `SUCCEEDED`, `PARTIAL` (indicators incomplete) or `FAILED` (invalid data) |
| `status_reason` | why a file is PARTIAL (empty otherwise) |

## `anomalies_tunisia.csv` (consumption) and `anomalies_tunisia_production.csv`
Only months that are **evaluated** appear (consumption: 71 months 2011-04 → 2022-03; production: 150 months 2014-01 → 2026-06).
Months replaced, suspect, or without enough clean history are not evaluated and have no row.

| Column | Meaning |
|---|---|
| `series` | `consumption` (project series) or `production` (secondary; production ≠ consumption: includes exports and losses) |
| `month`, `unit` | `YYYY-MM`; `GWh` |
| `actual_gwh` | observed (cleaned) value; equals the raw value for evaluated months |
| `expected_gwh` | causal expected value: median of previous 12 months × median seasonal index of the same month in the 3 previous years (uses only earlier months) |
| `residual_gwh`, `residual_pct` | actual − expected (GWh); 100 × residual / expected |
| `z_robust` | **empty** — robust z-score belongs to the MAD detector (another team member) |
| `if_score` | Isolation Forest score in [0,1] (`−score_samples`); larger = more isolated; **no sign** (use `residual_gwh`) |
| `if_threshold` | month-specific threshold = (1−c) quantile of training scores, c = 5 %; computed without this month |
| `alert_if` | 1 if `if_score > if_threshold` (c = 5 %), else 0. `alert_if_c02`, `alert_if_c10`: same at c = 2 % and 10 % |
| `if_seed_freq` | fraction of 20 random seeds that flag the month at c = 5 % (stability) |
| `n_train` | number of earlier months used to train the model for this month |
| `n_detectors` | number of detectors **of this module** that alerted (0 or 1). The 2-of-3 vote happens at integration, by summing detectors |
| `severity` | `high` if also flagged at c = 2 %, `medium` if flagged at c = 5 % only, `none` otherwise. Ordinal, based on nominal budgets — not a probability |
| `anomaly_type` | `unexplained` for alerts (no weather or event data available here), `none` otherwise. No cause is claimed |
| `explained_share` | **empty** — needs weather data |
| `main_factor` | `none_identified` for alerts |
| `data_flag` | `ok` for all evaluated months (replaced/suspect months are not evaluated) |
| `provenance_flag` | `ok`, `non_raw_precision` (consumption 2021: values with > 2 decimals, probably computed/estimated, primary source to retrieve), `provisional_ins`, `source_missing` (production 2015-10 → 2016-06) |
| `review_status` | `NOT_APPLICABLE` (no alert), `TO_REVIEW`, or `TO_REVIEW_DATA_FIRST` (alert on a month with a provenance flag: check the data before any explanation) |
| `evidence_id` | key into `evidence.csv` (alerts only) |
| `summary` | one-sentence description of the alert (alerts only) |

## `diagnostic_alerts.csv`
Alerts of both series: `series`, `month`, `origin` (`model_residual`; `balance_residual` is not produced — no STEG balance data),
`severity`, `review_status`, `evidence_id`, `detector`.

## `evidence.csv`
One row per alert. Evidence here = **provenance of the data point**, not an explanation: `document` (source string of the raw file),
`page` (empty: not documented in the raw file), `raw_file`, `raw_row` (row in the raw file, header = row 1),
`processed_file`, `quality_flag`, `note`.

## `detection_performance.csv`
Walk-forward test with **injected** anomalies: in 20 % of the evaluated months (1000 random draws) the real value is multiplied
by (1 ± 5, 10, 20 %). Model and threshold are those learned on the clean past; each injected month is scored independently
(an isolated spike in a clean history — optimistic compared with clustered or persistent anomalies).
Columns: `detector`, `series`, `c`, `injected_sign`, `magnitude_pct`, `n_eval`, `n_injected`, `n_draws`, `precision`, `recall`, `f1`,
`false_alarm_rate` (with `_sd` = standard deviation over draws). A real (non-injected) month flagged counts as a **false alarm**
even though it could be a genuine anomaly (conservative). Not a performance on real anomalies: there are no labels.

## `known_events_check.csv`
March, April, May 2020 for both series: evaluated or not (with the reason), residual, alert at c = 5 %, seed frequency.
No events calendar exists in the repository; the 2020 period is the PDF's test case.

## Quality and provenance flags (`data/processed/*_monthly_clean.csv`)
`data_flag`: `ok` / `imputed_value` (invalid value replaced; not an observation) / `suspect_value` (kept, not used for training or evaluation).
`data_note`: months flagged next to another flagged month — **unverified hypothesis** of a reporting misallocation between neighbouring months.
`provenance_flag`: see above. `source`, `raw_row`: traceability to the raw file.
