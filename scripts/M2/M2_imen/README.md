# M2_imen — Model 2: Isolation Forest anomaly detection on Tunisian electricity series

Isolation Forest (IF) applied to the monthly **relative residual** (`residual_pct`) of Tunisian electricity
**consumption** (2005-01 → 2022-03, data.gov.tn + INS) and **production** (2007-10 → 2026-06, INS), in strict
walk-forward (model and threshold of each month use earlier months only), with an anti-leakage rule.
Flagged months are **candidates to investigate**, not confirmed anomalies, not proven faults, not identified causes.

> This folder covers Isolation Forest only. The MAD detector belongs to another team member and is neither implemented
> nor compared here. The dataset is the project's own monthly series, **not** the Ember 78-month window described in the
> team PDF (see `docs/pdf_compliance.md` for what that implies).

## Run (from `M2_imen/`, Python 3.12)
```bash
python -m pip install -r requirements.txt
python src/data_validation.py        # cleaning + quality/provenance flags  -> data/processed/
python src/residuals.py              # causal expected value and residuals  -> results/csv/residus_*.csv
python src/isolation_forest.py       # walk-forward IF, 20 seeds, injection scores (~10-15 min on one core)
python src/export_contract.py        # team-contract outputs                -> results/contract/
python tests/test_data_and_methods.py
python tests/test_contract.py
```
Scripts overwrite `data/processed/` and `results/`. All paths are resolved from the script location.

## Team-contract outputs (`results/contract/`, English, long format, ISO dates `YYYY-MM`)
| File | Content |
|---|---|
| `anomalies_tunisia.csv` | **Consumption** (the project series): one row per evaluated month, actual/expected/residual, IF score/threshold/alert, severity, type, evidence id |
| `anomalies_tunisia_production.csv` | Same schema for production (secondary series — filter on `series`) |
| `diagnostic_alerts.csv` | Alerts only (both series): origin, severity, review status, evidence id |
| `evidence.csv` | Evidence = data provenance of each alerted month (document, raw file, raw row; page left empty when unknown) |
| `detection_performance.csv` | Precision / recall / F1 / false-alarm rate on **injected** anomalies (±5, 10, 20 %) |
| `known_events_check.csv` | Is the March–May 2020 Covid period detected? (and if not, why) |
| `run_metadata.json` | `run_id`, `dataset_version` (hash of raw files), `model_version`, seeds, library versions |

Every contract file carries `run_id`, `dataset_version`, `model_version`, `status`. Anomaly/alert/evidence files are
**PARTIAL** on purpose (no weather, no events calendar, no `z_robust` here). Columns that cannot be computed are left
**empty**, never 0. Column meanings: `docs/data_dictionary.md`.

## Other outputs
`results/csv/` — `residus_*.csv` (expected, residuals, quality flags), `e1_v1_scores_*` (A: 20 seeds, B: 1 seed),
`e1_v1_injection_scores_*`, `e1_v1_summary.csv`. `results/figures/` — expected vs actual, flagged months (gaps and
unverified-provenance months are visible). `results/reports/e1_results_interpretation.md` — interpretation.

## Read first
`docs/pdf_compliance.md` (PDF requirement → status), `docs/limitations.md` (limits to quote), `docs/methodology.md`,
`docs/decisions.md`, `docs/experiments_log.md`.
