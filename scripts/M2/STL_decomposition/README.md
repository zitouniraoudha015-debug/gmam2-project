# M2 — Robust STL decomposition detector

`STL_decompostition.py` consolidates four input sources into two monthly Tunisia electricity series, consumption and production, then runs one robust STL detector per series. It does not perform the multi-detector vote or identify the cause of an alert.

## Inputs used

| Profile | Input, relative to repository root | Value used | Coverage | Months |
|---|---|---|---|---:|
| `consumption` | `scripts/M2/STL_decomposition/cleaned/consumption_monthly_cleaned.csv` | `consumption_gwh` | 2007-10–2022-03 | 174 |
| `production` | `scripts/M2/STL_decomposition/cleaned/production_monthly_cleaned.csv` | `production_gwh` | 2007-10–2026-06 | 225 |
| `oos` | `scripts/modele_M1/oos_residuals_tunisia.csv` | `actual_gwh` | 2023-01–2026-06 | 42 |
| `master` | `scripts/modele_M1/master_monthly_tunisia.csv` | `demand_gwh` | 2020-01–2026-06 | 78 |

All values are monthly GWh. `month` is the time key. The OOS file also supplies `run_id` for per-row provenance: STL uses its **actual values**, not its M1 expectations or residuals. The master has 78 months in the current file, not 82; its other columns are not used in STL. `demand_provisional` is propagated to the master results when present. For other profiles the provisional flag defaults to false and should not be read as an independent certification of finality.

The inputs are joined by month into `cleaned/integrated_monthly_tunisia.csv`, preserving master and OOS columns with prefixes. From that panel the pipeline builds two targets: `cleaned/consumption_combined.csv` and `cleaned/production_combined.csv`. The consumption and production detector outputs include matching M1 context columns. STL fits each target as a single **univariate** series; other M1 covariates and expectations are context, not explanatory features.

For **consumption**, the workbook value takes priority, followed by OOS `actual_gwh`, then master `demand_gwh` when neither is available. The current combined series uses 174 workbook months, 9 master months (2022-04–2022-12) and 42 OOS months (2023-01–2026-06). For **production**, the cleaned INS production value takes priority; master `ctx_generation_gwh` fills gaps only. Currently all 225 months come from INS, so master generation and OOS remain comparison/context columns, not extra production observations. OOS is not substituted for production. OOS and master are not independent observations.

Each target has `selected_source`, `measurement_basis`, `value_status` and `measurement_break`, with source/run ID and provisional fields. Unknown provisional status is blank, not false. The auxiliary `m1_actual_gwh` column in the panel uses master first, then OOS; it is for comparison and is **not** the selection rule for the consumption target. `m1_oos_minus_master_gwh` and `m1_oos_master_conflict` expose differences; the current 42-month overlap agrees exactly. Production and master generation differ by 90.1 GWh in 2020-09; INS remains the selected production value.

**Important:** in this Tunisia snapshot, Ember's monthly demand equals generation because monthly net imports are not published (see `data/sarra/teip-data/Readme.md`). The 51 M1-backed consumption months are therefore **generation-equivalent proxies, not verified end-use consumption**. They are labeled `proxy_generation_equivalent`, included in the STL fit and scoring, and may create a structural break at 2022-04. Alerts around this transition or on proxy months are not proof of an end-use anomaly. The OOS file's `actual_gwh` is copied from master demand; its two M1 expectation columns are preserved but not fed to STL. The M1 with-events model also uses contemporaneous generation, so its forecast interpretation requires a separate leakage review. None of the M1 contextual fields establish a physical energy balance.

`clean_inputs.py` reads `input/raw/Ecart_conso_prod.xlsx` (`Dataset` sheet, `Consommation`) and the production CSV in `input/raw/`. The workbook starts in 2007-10 and provides no underlying consumption source or correction method. The production input accepts comma- or semicolon-separated columns. Both series are normalized to a monthly grid; nonpositive and missing values are estimated only when the same month in both adjacent years has an observed positive value. The original value and estimate status are retained. Extreme observations are flagged rather than changed. `cleaned/cleaning_summary.json` records the resulting counts; missing production source references remain blank rather than being invented.

## Mathematical method

For each profile, robust STL (Seasonal-Trend decomposition using LOESS) models the series as

$$y_t = T_t + S_t + R_t,$$

where $T_t$ is the slowly changing trend, $S_t$ is the evolving 12-month seasonal component, and $R_t$ is the remainder. The fitted in-sample baseline is $\widehat y_t = T_t+S_t$, and $R_t=y_t-\widehat y_t$. STL alternates locally weighted LOESS smoothers: seasonal subseries (e.g. all Januaries) are smoothed, a low-pass adjustment separates them from the trend, and the deseasonalized series is smoothed to update the trend. Robust iterations down-weight large residuals so they have less influence on the fitted components. Here statsmodels uses period 12, seasonal window 13, `robust=True`, two inner iterations and one robust outer iteration. LOESS uses observations on both sides of a month: this is a retrospective decomposition, **not an out-of-sample forecast**.

For observed and explicitly labeled M1-proxy remainders (excluding estimates and unverified corrections), the detector calculates

$$m=\operatorname{median}(R_t),\qquad MAD=\operatorname{median}(|R_t-m|),\qquad z_t=0.6745\frac{R_t-m}{MAD}.$$

`strong` means $|z_t|>3$; `medium` means $2<|z_t|\le3$; otherwise the alert is `none`. The factor 0.6745 scales MAD to be comparable to standard deviations under normality. A zero or undefined MAD causes the run to fail. `residual_pct` is $100R_t/(T_t+S_t)$, blank if the denominator is zero. Strengths in the run summary use $\max(0,1-\mathrm{Var}(R)/\mathrm{Var}(R+C))$ for component $C=T$ or $C=S$, over scored months.

No weather, calendar, COVID or event covariates are used to fit STL. The COVID window is only used for reporting and evaluation exclusion. Alerts are deviations for investigation, not proof of an error or cause.

## Data quality and caveats

- Dates are normalized to months; duplicate months, invalid dates, nonpositive or nonfinite values, fewer than 24 valid values, or fewer than 24 non-estimated observed values cause failure. Internal missing months are linearly interpolated **for fitting only**, omitted from the detector output, and cause `PARTIAL` status. No values are extrapolated beyond the first and last valid observation.
- Five revised workbook values (2016-01, 2016-02, 2016-08, 2016-09 and 2020-04) differ from the previously supplied workbook; their correction method is undocumented. They are marked `corrected_unverified`, participate in the fit, but are not scored (`alert_level=not_evaluated`, blank `z_robust` and `alert_stl`). The consumption series cannot independently assess the 2020-04 lockdown month. The revised 2016-09 value is 1,316.6 GWh, not the former 11,152.1 GWh.
- Two other consumption observations are flagged for review and retained. Source references remain missing for nine production months. Production and consumption source definitions should not be assumed identical.
- STL has edge effects, especially near the start/end and the 2020 lockdown. Short OOS coverage limits reliability. Estimates, any interpolated gaps and neighboring months can affect nearby STL components. M1 source values may be provisional; consult their original metadata.

## Outputs

Each profile has its own `output/<profile>/` directory containing:

| File | Contents |
|---|---|
| `detector_stl.csv` | One row per available input month; STL components, remainder, score, alert and provenance. |
| `stl_plot.png` | Observed series, trend, seasonal component and remainder, with scored medium and strong alerts. |
| `run_info_stl.json` | Input path and value column, parameters, status, range, gap and quality counts, strengths, alerts and COVID window summary. |
| `detection_performance_stl.csv` | Synthetic shock results; omitted when `--no-eval` is used. |

Detector columns include `actual_gwh` (input value; consult `value_status` before treating it as observed), `expected_stl_gwh`, `trend_gwh`, `seasonal_gwh`, `residual_gwh`, `residual_pct`, `z_robust`, `alert_level`, `alert_stl`, `direction`, `value_status`, `quality_flag`, `source_reference`, `source_run_id`, `is_provisional`, `run_id`, `dataset_version`, `model_version`, and `status`. A flagged quality observation remains eligible for scoring and fitting; the flag is not an automatic correction. Source reference and run ID fields are populated only when present in the input.

Evaluation injects positive 5%, 10%, and 20% shocks into 8% of eligible months per draw (at least one), with 100 draws and seed 42. Observed and M1-proxy months are eligible; 2020-03–2020-06, estimates, and unverified corrections are excluded. The detector is refitted for every draw; precision, recall, F1 and false-alert rate are computed against injected labels at both thresholds. Genuine pre-existing anomalies are unlabeled and may be counted as false positives, so these metrics are simulations, not measured real-world accuracy.

## Latest execution (2026-11-29, revised production input)

| Profile | Status | Strong | Medium | None | Not evaluated |
|---|---|---:|---:|---:|---:|
| consumption | SUCCEEDED | 14 | 21 | 185 | 5 |
| production | SUCCEEDED | 11 | 17 | 197 | 0 |

Both runs cover 225 months from 2007-10 to 2026-06 with zero fit-only gaps. The integrated panel has master data for 78 months and OOS data for 42. The production input has nine missing source references. COVID-window alerts are recorded in each run summary.

## Reproduce

Install Python dependencies `pandas>=2`, `numpy`, `statsmodels`, and `matplotlib`; `openpyxl` is also needed to regenerate the cleaned inputs from the workbook. From this directory:

```powershell
python clean_inputs.py
python STL_decompostition.py --data-source all --dataset-version combined-2026-11
python -m unittest discover -s . -p 'test_*.py' -v
```

To run only one analysis, use `--data-source consumption` or `production`. `--out-dir` changes the output root (profile subdirectories are still created), `--no-eval` skips simulations, and `--eval-draws` controls their number. Each run replaces its own standard output files and clears old performance/plot files on failure or when evaluation is skipped; it does not delete the source data.
