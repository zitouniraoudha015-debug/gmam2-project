# Compliance with the team PDF ("Structure finale du projet et fiches par groupe", 4 Nov 2026)

The PDF prevails over earlier texts. This table states, for the **M2 group sheet** and the **common rules**, what this folder does.
It deliberately uses the project's own series (consumption 2005–2022, production 2007–2026), **not** the Ember 78-month window.

## Common rules
| Rule | Status |
|---|---|
| Long format, explicit units, no 0 for a missing value | Done (empty cell / no row); checked in `tests/test_contract.py` |
| `run_id`, `dataset_version`, `model_version`, status on every published result | Done in `results/contract/` |
| Statuses SUCCEEDED / PARTIAL / FAILED | Done; anomaly, alert and evidence files are PARTIAL (see `status_reason`) |
| One source per indicator, documented | Partly: sources documented per row; the consumption "Sources" sheet still has a "[Compléter…]" placeholder and 2021 values look non-raw |
| An anomaly is an item to investigate, not a proven fault; no causality | Respected (`anomaly_type = unexplained`, `review_status`) |
| Provisional recent values flagged | Partly: INS provisional (2022-01 → 03) and unverified recent production are flagged / documented |
| English content | Contract files and new documents: yes. Older documents (`decisions`, `methodology`, `experiments_log`, `limitations`, report) are still in French |

## M2 steps
| PDF step | Status here |
|---|---|
| 1. Out-of-sample residuals with M1's temporal method, no event variables | **Partly.** M1 is not available; a causal expected value (no future, no events) replaces M1's naïve baseline, as the PDF allows ("référence naïve saisonnière"). To swap in M1: provide `oos_residuals_tunisia.csv` for the same months |
| 2. Robust z / MAD detector | **Not here** (another team member). `z_robust` left empty |
| 3. STL detector | **Not here** |
| 4. Isolation Forest, contamination justified and tested | **Partly.** IF on one variable (`residual_pct`); budgets c = 2/5/10 % compared; tested with injected anomalies. The PDF's multivariate version (temperature gap, degree-days, Ramadan, working days) is **not possible** without those data |
| 5. 2-of-3 vote, severity | Not here: `n_detectors` counts this module only (0/1); the vote is done at integration. `severity` is defined from c = 2 % / 5 % |
| 6. Explanation: event → weather → unexplained | **Not possible** (no events calendar, no weather). All alerts are `unexplained`, labelled to investigate |
| 7. Reconciled energy balance | **Not produced** (no STEG balance data) — no `energy_balance.csv` |
| 8. Tests: lockdown detected? injected anomalies +5/10/20 % with several draws, precision/recall/F1/false alarms, threshold sensitivity | **Done** — `known_events_check.csv`, `detection_performance.csv` (1000 draws, 3 thresholds) |

## Output files of the PDF M2 sheet
`anomalies_tunisia.csv` ✔ (PARTIAL) · `detection_performance.csv` ✔ · `diagnostic_alerts.csv` ✔ (PARTIAL) · `evidence.csv` ✔ (provenance only, PARTIAL) · `energy_balance.csv` ✘ (no data).

## What this implies for integration
- Key: `month` (`YYYY-MM`). Consumption units: GWh. **Overlap with Ember window: 2020-01 → 2022-03 only** (27 months); the two consumption series
  have different definitions (data.gov.tn HT+MT+BT vs Ember national demand) and must not be mixed silently.
- To integrate with the MAD detector: join on `series`, `month`; vote = sum of detector alerts.
- Open team decision: keep this longer series as a complementary analysis, or re-run the same code on the Ember series.
