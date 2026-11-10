# M2 – Decomposition detector (robust STL)

Script: `STL_decompostition.py` · Project spec: *TEIP – Structure finale du projet*, M2 step 3
("Détecteur par décomposition : STL robuste, même règle sur son résidu").

This is **detector 2 of 3** in the M2 vote (statistical, decomposition, Isolation Forest).
The vote itself (anomaly if ≥ 2 of 3 detectors agree), the event / weather explanation,
the reconciled balance and the final `anomalies_tunisia.csv` are done by other M2 scripts.

## What the detector does

1. Reads the monthly actual demand of Tunisia (`actual_gwh`).
2. Fits a **robust STL** (period 12) on that series alone. It uses **no event variable**
   (no Ramadan, no covid index, no calendar), so it cannot absorb the events it is meant to
   reveal. Events are used later, by the explanation step, to label the anomalies found.
3. Applies the **shared rule** to the STL residual, with the same constants as every detector:

   `z = 0.6745 × (residual − median) / MAD`  ·  strong alert if `|z| > 3`  ·  medium alert if `|z| > 2`

4. Publishes the result with `run_id`, `dataset_version`, `model_version` and `status`.

STL fits trend and seasonality on the whole series (two-sided smoother). It is a decomposition,
not a forecast, so no in-sample forecast is involved.

## Technologies

| Technology | Use |
|---|---|
| Python 3, `pandas`, `numpy` | CSV reading and writing, monthly grid, rule, evaluation |
| `statsmodels` `STL` | Robust STL (LOESS-based decomposition) |
| `matplotlib` (Agg) | `stl_plot.png`, saved without opening a window |
| `argparse`, `json`, `pathlib` | Command line, run summary, portable paths |

`pip install pandas numpy statsmodels matplotlib`

## Inputs

### Real paths (resolved in this repository)

| File | Path (repo-relative) | Columns | Range | Status |
|---|---|---|---|---|
| OOS residuals (M1 output) | `scripts/modele_M1/oos_residuals_tunisia.csv` | `month`, `actual_gwh`, `run_id` | 2023-01 → 2026-06 (42 months) | **Primary** |
| Master monthly covariates | `scripts/modele_M1/master_monthly_tunisia.csv` | `month`, `demand_gwh` (+ 40+ others) | 2020-01 → 2026-06 (82 months) | **Fallback** |
| Ember monthly demand (extended baseline) | `data/sarra/teip-data/data/clean/demand_monthly_countries.csv` | `country`, `indicator`, `month`, `value` | 2020-01 → 2026-06 (82 months) | **Backfill for 2020-2022** |

**Data merge strategy (for extended 78-month coverage):**
1. If OOS residuals exist (2023+): Use OOS actual demand
2. Backfill 2020-2022 gap: Use Ember monthly demand
   - Indicator: `electricity_demand_gwh_per_day`
   - Country filter: `country == "TUN"`
   - Unit conversion: `GWh/day → GWh/month` by multiplying by days in month
   - This provides continuous 2020-01 to 2026-06 series (78 months)
3. If neither source: Fallback to master's `demand_gwh` column (covers 2020+ but lower precedence)

**Column names used by the script:**
- `col_month`: `month`
- `col_actual`: `actual_gwh` (in oos file, 2023+)
- `col_master_actual`: `demand_gwh` (in master file, 2020+ fallback)
- Ember: filtered by `country="TUN"`, `indicator="electricity_demand_gwh_per_day"`, converted from GWh/day

Alternative master file also exists: `data/sarra/teip-data/data/clean/master_monthly_tunisia.csv` (same structure).

**Last execution result:**
```
[SUCCEEDED] stl_20261110T000455Z | ember_backfill+oos (2020-01 → 2026-06) | 78 months 2020-01 -> 2026-06
alerts: {'strong': 2, 'medium': 5, 'none': 71} | covid detected: True
```

- **Historical coverage extended from 42 months (2023-01) to 78 months (2020-01)**
- COVID-19 lockdown (2020-03 to 2020-06) now detected by STL (medium alert in 2020-04)
- Seasonal strength: 0.958 (robust fit on longer history)
- 0 interpolated gap months (perfect continuity)

**Configured load behavior:**
The script first tries the OOS file. If not found, it falls back to the master file. Only the monthly actual demand series is used.

**Input checks:** duplicated months, missing columns, non-positive demand values, and fewer than 24 valid months all trigger status `FAILED`. A missing value (gap) is never replaced and gets no output row.

## Outputs

All outputs are written to `output/` folder **next to the script**:

| File | Content |
|---|---|
| `detector_stl.csv` | **Main deliverable**, one row per month with alert levels, residual, z-score, source traceability |
| `detection_performance_stl.csv` | Precision, recall, F1, false-alert rate by anomaly magnitude (5%, 10%, 20%) and alert threshold |
| `run_info_stl.json` | Execution status, alert counts, STL strength measures, 2020 lockdown detection result, parameters |
| `stl_plot.png` | Four-panel plot (observed, trend, seasonal, remainder) with medium and strong alerts marked |

### Columns of `detector_stl.csv`

| Column | Meaning |
|---|---|
| `month`, `country` | `YYYY-MM`, `TUN` |
| `detector` | `stl_robust` |
| `actual_gwh` | Observed demand |
| `expected_stl_gwh` | Trend + seasonal (what the decomposition expects) |
| `trend_gwh`, `seasonal_gwh` | STL components |
| `residual_gwh`, `residual_pct` | Remainder in GWh and as % of `expected_stl_gwh` |
| `z_robust` | Shared-rule score (signed) |
| `alert_level` | `strong`, `medium` or `none` |
| `alert_stl` | `True` if medium or strong (**assumption**: this is the detector's vote) |
| `direction` | `positive` or `negative` residual; used later to match the sign of an event's expected effect |
| `is_provisional` | `True` from 2025-01 (Ember values may be revised) |
| `source_run_id` | `run_id` of the M1 file read |
| `run_id`, `dataset_version`, `model_version`, `status` | Traceability. `status` is `SUCCEEDED`, `PARTIAL` (a gap was interpolated to let STL run) or `FAILED` (header-only file, details in `run_info_stl.json`) |

### How the evaluation works (M2 step 8)

On the real series, a share of the months outside the 2020 lockdown window is multiplied by
1.05 / 1.10 / 1.20 over 100 random draws. STL and the rule are rerun each time. Precision,
recall, F1 and the false-alert rate are computed on the evaluation months, for the medium-or-strong rule
(`|z| > 2`) and the strong rule (`|z| > 3`). The run also reports whether the 2020 lockdown
months are flagged (`covid_lockdown_detected` in `run_info_stl.json`). Skip with `--no-eval`.

## Run

```bash
python STL_decompostition.py                                  # uses the paths in CFG
python STL_decompostition.py --oos path/oos.csv --master path/master.csv \
       --out-dir output --dataset-version 2026-11-07
```

## Settings and cautions

- `seasonal=13`, `outer_iter=1`. Statsmodels' default robust loop (15 outer iterations)
  shrinks the residual MAD on short series, which makes the MAD-based rule over-alert
  (on clean synthetic data it flagged about 7 % of months as strong; `outer_iter=1` gave
  about 2 %). This was measured on synthetic data only: **check `false_alert_rate` in
  `detection_performance_stl.csv` on the real series** before fixing the setting.
- With 78 months there are few normal months. Thresholds are documented choices, not proof.
- Edge effect: the 2020 lockdown starts 2 months after the window begins, so the trend is
  poorly estimated at the start of the series and `2020-01` / `2020-02` may be flagged.
- An alert is a deviation to investigate, not a proven failure or an identified cause.
- Ember values for 2025 and 2026-H1 are provisional: rerun the script before each delivery.
