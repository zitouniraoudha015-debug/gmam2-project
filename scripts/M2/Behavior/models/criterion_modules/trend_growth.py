#!/usr/bin/env python3
"""Stage 05 - robust trend and growth analysis of electricity consumption.

Reads
    features/feature_base.csv from an existing run (stages 01 and 02 complete).

Writes
    features/trend_growth.csv          monthly trend / growth features by variant
    features/trend_growth_summary.csv  full-period and rolling-trend summaries
    figures/trend_growth_trend.png
    figures/trend_growth_yoy.png
    figures/trend_growth_residuals.png
    figures/trend_growth_rolling_slopes.png
    metrics/trend_growth.json
and adds its entry to run_manifest.json.

The default variants mirror the earlier criterion modules:
    main         value_per_day; stage-01 masked months remain missing
    sensitivity  value_per_day_sensitivity; flagged months are also masked
    covid_masked main series with the configured COVID months removed

The full-sample Theil-Sen line and its residuals are retrospective descriptive
statistics. They are NOT forecasts and are not leakage-safe features. YoY
rates and trailing rolling slopes use only the current and earlier months, so
they are suitable for time-ordered downstream feature construction.

Settings for this module live in MODULE_CONFIG below. The shared config.yaml is
used for project paths, run settings and the quality/COVID policies established
by stages 01 and 02.

Run from the Behavior folder:
    python models/criterion_modules/trend_growth.py [--run-id RUN_ID]
    python models/criterion_modules/trend_growth.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
MODELS = HERE.parent
if str(MODELS) not in sys.path:
    sys.path.insert(0, str(MODELS))

from ingest_validate import (  # noqa: E402
    StageFailure,
    json_default,
    load_config,
    now_utc,
    resolve,
    ym,
)
from feature_base import find_run, read_manifest  # noqa: E402

STAGE = "05_trend_growth"
NAME = "trend_growth"

# =============================================================================
# MODULE SETTINGS
# =============================================================================
MODULE_CONFIG = dict(
    variants=["main", "sensitivity", "covid_masked"],
    confidence_level=0.95,
    min_trend_obs=36,
    yoy_lag_months=12,
    cagr_min_months=12,
    # Trailing windows are measured in calendar months. A slope is stored at
    # each window end if enough observed months are available inside the window.
    rolling_windows=[36, 60, 84],
    rolling_min_obs=24,
    rolling_min_fraction=0.75,
    # 1 = calculate a trailing slope at every month; increase to thin the output.
    rolling_step_months=1,
    sensitivity_slope_warn_pct=10.0,
    # Diagnostic figures
    figure_dpi=150,
    figure_size=(10, 4.5),
)

VARIANTS = {
    "main": ("value_per_day", False),
    "sensitivity": ("value_per_day_sensitivity", False),
    "covid_masked": ("value_per_day", True),
}

REQUIRED = [
    "value_per_day",
    "value_per_day_sensitivity",
    "in_covid_window",
    "is_masked",
    "is_flagged",
]

# These are calculated without using observations after the month being scored.
TIME_SAFE_COLUMNS = ["yoy_growth_pct", "yoy_growth_acceleration_pp"]


# ---- loading -----------------------------------------------------------------
def _as_bool(series: pd.Series, name: str) -> pd.Series:
    """Parse bool columns safely; do not let the string 'False' become True."""
    if pd.api.types.is_bool_dtype(series):
        return series.fillna(False).astype(bool)
    mapping = {
        "true": True, "1": True, "yes": True, "y": True,
        "false": False, "0": False, "no": False, "n": False,
    }
    values = series.astype("string").str.strip().str.lower()
    unknown = values.notna() & ~values.isin(mapping)
    if unknown.any():
        raise StageFailure(
            f"feature_base.csv column '{name}' has unrecognized boolean value(s): "
            f"{values[unknown].unique().tolist()[:5]}"
        )
    return values.map(mapping).fillna(False).astype(bool)


def load_features(run_dir: Path) -> pd.DataFrame:
    path = run_dir / "features" / "feature_base.csv"
    if not path.exists():
        raise StageFailure(f"No feature_base.csv in {run_dir}: run stage 02 first")

    try:
        feat = pd.read_csv(path, parse_dates=["month"])
    except (ValueError, pd.errors.ParserError) as exc:
        raise StageFailure(f"Could not read feature_base.csv: {exc}") from exc

    if "month" not in feat.columns:
        raise StageFailure("feature_base.csv lacks required column 'month'")
    missing = [c for c in REQUIRED if c not in feat.columns]
    if missing:
        raise StageFailure(f"feature_base.csv lacks column(s) {missing}")

    if feat["month"].isna().any():
        raise StageFailure("feature_base.csv contains missing or invalid month values")
    feat = feat.set_index("month")
    if feat.index.has_duplicates:
        dup = ym(feat.index[feat.index.duplicated(keep=False)].unique())
        raise StageFailure(f"feature_base.csv contains duplicate month(s): {dup[:8]}")
    if not feat.index.is_monotonic_increasing:
        raise StageFailure("feature_base.csv is not in chronological order")

    expected = pd.date_range(feat.index.min(), feat.index.max(), freq="MS", name="month")
    if not feat.index.equals(expected):
        raise StageFailure("feature_base.csv is not a regular monthly series")

    for col in ("in_covid_window", "is_masked", "is_flagged"):
        feat[col] = _as_bool(feat[col], col)
    for col in ("value_per_day", "value_per_day_sensitivity"):
        feat[col] = pd.to_numeric(feat[col], errors="coerce").astype(float)
        invalid = feat[col].notna() & ~np.isfinite(feat[col])
        if invalid.any():
            raise StageFailure(f"feature_base.csv column '{col}' contains non-finite values")
        if (feat[col].dropna() <= 0).any():
            raise StageFailure(
                f"feature_base.csv column '{col}' contains non-positive values; "
                "check stage-01 quality handling"
            )
    return feat


def check_previous_stages(manifest: dict) -> None:
    stage2 = manifest.get("stages", {}).get("02_feature_base", {})
    if stage2.get("status") != "SUCCEEDED":
        raise StageFailure(
            f"Stage 02 status is {stage2.get('status')!r}: run feature_base.py first"
        )
    if stage2.get("leakage_check") not in (None, "PASSED"):
        raise StageFailure("Stage 02 leakage check did not pass")


def variant_series(feat: pd.DataFrame, name: str) -> pd.Series:
    if name not in VARIANTS:
        raise StageFailure(f"Unknown variant '{name}' in MODULE_CONFIG")
    column, mask_covid = VARIANTS[name]
    if column not in feat.columns:
        raise StageFailure(f"Column '{column}' is needed for variant '{name}'")
    values = feat[column].astype(float).copy()
    if mask_covid:
        values.loc[feat["in_covid_window"]] = np.nan
    values.name = name
    return values


# ---- estimators and features -------------------------------------------------
def _theil_sen(values: pd.Series, min_obs: int, confidence_level: float):
    """Fit against calendar-month positions, preserving gaps in the time axis."""
    y = values.to_numpy(dtype=float)
    x = np.arange(len(values), dtype=float)
    ok = np.isfinite(y)
    if int(ok.sum()) < min_obs:
        return None
    result = stats.theilslopes(y[ok], x[ok], alpha=confidence_level)
    return {
        "slope": float(result.slope),
        "intercept": float(result.intercept),
        "slope_ci_low": float(result.low_slope),
        "slope_ci_high": float(result.high_slope),
        "n": int(ok.sum()),
        "x_origin": float(x[0]) if len(x) else 0.0,
        "fit_start_position": int(np.flatnonzero(ok)[0]),
        "fit_end_position": int(np.flatnonzero(ok)[-1]),
    }


def _rolling_theil_sen(
    values: pd.Series,
    window: int,
    min_obs: int,
    step: int,
    confidence_level: float,
) -> pd.Series:
    """Trailing Theil-Sen slope; the estimate at t uses only months <= t."""
    out = pd.Series(np.nan, index=values.index, dtype=float)
    if window < 3:
        return out
    y = values.to_numpy(dtype=float)
    x = np.arange(len(values), dtype=float)
    for end in range(window - 1, len(values), step):
        start = end - window + 1
        yw = y[start : end + 1]
        xw = x[start : end + 1]
        ok = np.isfinite(yw)
        if int(ok.sum()) < min_obs:
            continue
        fit = stats.theilslopes(yw[ok], xw[ok], alpha=confidence_level)
        out.iloc[end] = float(fit.slope)
    return out


def _cagr(values: pd.Series, min_months: int) -> dict:
    """Annualized compound growth between first/last valid observations."""
    valid = values.dropna()
    if len(valid) < 2:
        return dict(cagr_pct_per_year=np.nan, cagr_status="not enough valid endpoints",
                    cagr_start_month=None, cagr_end_month=None, cagr_elapsed_months=None)

    # Compare like with like: the first and last valid observation from the
    # same calendar month, so a seasonal high/low does not dominate CAGR.
    start_date = valid.index[0]
    comparable = valid[valid.index.month == start_date.month]
    if len(comparable) < 2:
        return dict(cagr_pct_per_year=np.nan,
                    cagr_status="no comparable same-calendar-month endpoints",
                    cagr_start_month=start_date.strftime("%Y-%m"),
                    cagr_end_month=None, cagr_elapsed_months=None)
    end_date = comparable.index[-1]
    elapsed = (end_date.year - start_date.year) * 12 + end_date.month - start_date.month
    start_value, end_value = float(comparable.iloc[0]), float(comparable.iloc[-1])

    common = dict(cagr_start_month=start_date.strftime("%Y-%m"),
                  cagr_end_month=end_date.strftime("%Y-%m"),
                  cagr_elapsed_months=int(elapsed))
    if elapsed < min_months:
        return dict(cagr_pct_per_year=np.nan, cagr_status=f"period shorter than {min_months} months",
                    **common)
    if start_value <= 0 or end_value <= 0:
        return dict(cagr_pct_per_year=np.nan, cagr_status="non-positive endpoint: CAGR undefined",
                    **common)

    rate = (end_value / start_value) ** (12.0 / elapsed) - 1.0
    return dict(cagr_pct_per_year=float(rate * 100.0), cagr_status="computed", **common)


def _monthly_features(
    values: pd.Series,
    fit: dict | None,
    mc: dict,
) -> pd.DataFrame:
    """Build retrospective trend columns and causal growth columns."""
    out = pd.DataFrame(index=values.index)
    out["consumption_gwh_per_day"] = values

    x = np.arange(len(values), dtype=float)
    if fit is None:
        trend = pd.Series(np.nan, index=values.index, dtype=float)
    else:
        # Do not extrapolate the fitted line beyond the first/last observed
        # month (notably important for masked leading/trailing observations).
        trend_values = fit["intercept"] + fit["slope"] * x
        in_fit_span = ((x >= fit["fit_start_position"])
                       & (x <= fit["fit_end_position"]))
        trend = pd.Series(np.where(in_fit_span, trend_values, np.nan), index=values.index)
    out["trend_estimate_gwh_per_day"] = trend
    out["detrended_residual_gwh_per_day"] = values - trend
    out["relative_deviation_from_trend_pct"] = np.where(
        trend > 0, (values / trend - 1.0) * 100.0, np.nan
    )

    lag = int(mc["yoy_lag_months"])
    prior = values.shift(lag)
    valid_yoy = values.notna() & prior.notna() & (prior > 0)
    yoy = pd.Series(np.nan, index=values.index, dtype=float)
    yoy.loc[valid_yoy] = (values.loc[valid_yoy] / prior.loc[valid_yoy] - 1.0) * 100.0
    out["yoy_growth_pct"] = yoy
    out["yoy_growth_acceleration_pp"] = yoy.diff()
    return out


def build_variants(feat: pd.DataFrame, mc: dict):
    """Return monthly feature frames, summary rows and per-variant fit details."""
    monthly_frames, summary_rows, details = [], [], {}
    windows = sorted({int(w) for w in mc["rolling_windows"]})
    if any(w < 3 for w in windows):
        raise StageFailure("MODULE_CONFIG rolling_windows must all be >= 3 months")
    if int(mc["rolling_step_months"]) < 1:
        raise StageFailure("MODULE_CONFIG rolling_step_months must be >= 1")
    if int(mc["min_trend_obs"]) < 3 or int(mc["rolling_min_obs"]) < 3:
        raise StageFailure("MODULE_CONFIG min_trend_obs and rolling_min_obs must be >= 3")
    if int(mc["yoy_lag_months"]) < 1 or int(mc["cagr_min_months"]) < 1:
        raise StageFailure("MODULE_CONFIG yoy_lag_months and cagr_min_months must be >= 1")
    if not 0 < float(mc["rolling_min_fraction"]) <= 1:
        raise StageFailure("MODULE_CONFIG rolling_min_fraction must be in (0, 1]")
    if not 0 < float(mc["confidence_level"]) < 1:
        raise StageFailure("MODULE_CONFIG confidence_level must be between 0 and 1")

    for variant in mc["variants"]:
        values = variant_series(feat, variant)
        fit = _theil_sen(values, int(mc["min_trend_obs"]), float(mc["confidence_level"]))
        monthly = _monthly_features(values, fit, mc)

        rolling_summary = {}
        for window in windows:
            min_obs = max(int(mc["rolling_min_obs"]),
                          int(np.ceil(window * float(mc["rolling_min_fraction"]))))
            col = f"rolling_slope_{window}m_gwh_day_per_month"
            monthly[col] = _rolling_theil_sen(
                values, window, min_obs, int(mc["rolling_step_months"]),
                float(mc["confidence_level"]),
            )
            slopes = monthly[col].dropna()
            rolling_summary[str(window)] = dict(
                window_months=window,
                min_observations=min_obs,
                n_estimates=int(len(slopes)),
                median_slope=float(slopes.median()) if len(slopes) else None,
                mean_slope=float(slopes.mean()) if len(slopes) else None,
                sd_slope=float(slopes.std(ddof=1)) if len(slopes) > 1 else None,
                min_slope=float(slopes.min()) if len(slopes) else None,
                max_slope=float(slopes.max()) if len(slopes) else None,
            )

        cagr = _cagr(values, int(mc["cagr_min_months"]))
        observed = values.dropna()
        residual = monthly["detrended_residual_gwh_per_day"].dropna()
        yoy = monthly["yoy_growth_pct"].dropna()
        accel = monthly["yoy_growth_acceleration_pp"].dropna()
        fit_summary = fit or {}
        trend_share = np.nan
        if len(observed) >= 2 and len(residual) >= 2 and observed.var(ddof=1) > 0:
            aligned = pd.concat([values.rename("y"),
                                 monthly["detrended_residual_gwh_per_day"].rename("resid")], axis=1).dropna()
            if len(aligned) >= 2:
                trend_share = 1.0 - aligned["resid"].var(ddof=1) / aligned["y"].var(ddof=1)

        first = observed.index[0] if len(observed) else None
        last = observed.index[-1] if len(observed) else None
        summary = dict(
            variant=variant,
            n_months_total=int(len(values)),
            n_observed=int(len(observed)),
            first_observed_month=first.strftime("%Y-%m") if first is not None else None,
            last_observed_month=last.strftime("%Y-%m") if last is not None else None,
            mean_consumption_gwh_per_day=float(observed.mean()) if len(observed) else None,
            theil_sen_slope_gwh_day_per_month=fit_summary.get("slope"),
            theil_sen_slope_gwh_day_per_year=(fit_summary["slope"] * 12.0 if fit else None),
            theil_sen_intercept_gwh_per_day=fit_summary.get("intercept"),
            slope_ci_low_gwh_day_per_month=fit_summary.get("slope_ci_low"),
            slope_ci_high_gwh_day_per_month=fit_summary.get("slope_ci_high"),
            confidence_level=float(mc["confidence_level"]),
            trend_variance_share=float(trend_share) if pd.notna(trend_share) else None,
            mean_yoy_growth_pct=float(yoy.mean()) if len(yoy) else None,
            median_yoy_growth_pct=float(yoy.median()) if len(yoy) else None,
            sd_yoy_growth_pct=float(yoy.std(ddof=1)) if len(yoy) > 1 else None,
            mean_yoy_growth_acceleration_pp=float(accel.mean()) if len(accel) else None,
            residual_sd_gwh_per_day=float(residual.std(ddof=1)) if len(residual) > 1 else None,
            residual_mad_gwh_per_day=float((residual - residual.median()).abs().median())
            if len(residual) else None,
            **cagr,
        )
        # Flatten rolling-window summaries in the CSV contract. The detailed
        # nested form is retained separately in the JSON metrics report.
        for window, rolling in rolling_summary.items():
            summary[f"rolling_{window}m_n_estimates"] = rolling["n_estimates"]
            summary[f"rolling_{window}m_median_slope"] = rolling["median_slope"]
            summary[f"rolling_{window}m_sd_slope"] = rolling["sd_slope"]
            summary[f"rolling_{window}m_min_slope"] = rolling["min_slope"]
            summary[f"rolling_{window}m_max_slope"] = rolling["max_slope"]
        monthly.insert(0, "variant", variant)
        monthly.insert(0, "month", monthly.index)
        monthly["is_flagged"] = feat["is_flagged"].to_numpy()
        monthly["is_masked"] = feat["is_masked"].to_numpy()
        monthly["in_covid_window"] = feat["in_covid_window"].to_numpy()
        monthly_frames.append(monthly.reset_index(drop=True))
        summary_rows.append(summary)
        details[variant] = dict(values=values, fit=fit, monthly=monthly.set_index("month"),
                                summary=summary, rolling_summary=rolling_summary)

    return pd.concat(monthly_frames, ignore_index=True), pd.DataFrame(summary_rows), details


# ---- validation --------------------------------------------------------------
def truncation_test(feat: pd.DataFrame, mc: dict) -> dict:
    """Verify YoY / trailing features do not change when future months are removed."""
    if len(feat) < 6:
        return dict(status="NOT_TESTED", reason="series too short")
    cut = max(3, int(len(feat) * 0.6))
    if cut >= len(feat):
        cut = len(feat) - 1
    failures = []
    for variant in mc["variants"]:
        full_values = variant_series(feat, variant)
        part_values = full_values.iloc[:cut]
        full_fit = _theil_sen(full_values, int(mc["min_trend_obs"]), float(mc["confidence_level"]))
        part_fit = _theil_sen(part_values, int(mc["min_trend_obs"]), float(mc["confidence_level"]))
        full = _monthly_features(full_values, full_fit, mc)
        part = _monthly_features(part_values, part_fit, mc)

        # Full-sample trend/residual columns intentionally change under truncation;
        # only causal YoY and trailing rolling slopes are expected to match.
        cols = list(TIME_SAFE_COLUMNS)
        for window in sorted({int(w) for w in mc["rolling_windows"]}):
            min_obs = max(int(mc["rolling_min_obs"]),
                          int(np.ceil(window * float(mc["rolling_min_fraction"]))))
            col = f"rolling_slope_{window}m_gwh_day_per_month"
            full[col] = _rolling_theil_sen(
                full_values, window, min_obs, int(mc["rolling_step_months"]),
                float(mc["confidence_level"]),
            )
            part[col] = _rolling_theil_sen(
                part_values, window, min_obs, int(mc["rolling_step_months"]),
                float(mc["confidence_level"]),
            )
            cols.append(col)
        bad = [c for c in cols if not np.allclose(
            part[c].to_numpy(dtype=float), full[c].iloc[:cut].to_numpy(dtype=float),
            equal_nan=True, rtol=1e-9, atol=1e-10,
        )]
        if bad:
            failures.append({"variant": variant, "columns_failing": bad})

    return dict(
        status="FAILED" if failures else "PASSED",
        cut_month=ym([feat.index[cut - 1]])[0],
        columns_checked=TIME_SAFE_COLUMNS + [
            f"rolling_slope_{int(w)}m_gwh_day_per_month"
            for w in sorted({int(w) for w in mc["rolling_windows"]})
        ],
        failures=failures,
        note="Full-sample trend and detrended residuals are retrospective, not leakage-safe.",
    )


def validation(summary: pd.DataFrame, details: dict, mc: dict, rep: dict) -> dict:
    out = {"variant_sensitivity": {}, "rolling_window_comparison": {}, "cagr": {}}
    by_variant = summary.set_index("variant")

    if "main" in details:
        main_slope = by_variant.loc["main", "theil_sen_slope_gwh_day_per_month"]
        for variant in details:
            if variant == "main":
                continue
            other_slope = by_variant.loc[variant, "theil_sen_slope_gwh_day_per_month"]
            if pd.notna(main_slope) and pd.notna(other_slope) and abs(float(main_slope)) > 1e-12:
                change = (float(other_slope) - float(main_slope)) / abs(float(main_slope)) * 100.0
            else:
                change = np.nan
            out["variant_sensitivity"][variant] = dict(
                slope_change_pct_vs_main=float(change) if pd.notna(change) else None,
                main_slope=float(main_slope) if pd.notna(main_slope) else None,
                variant_slope=float(other_slope) if pd.notna(other_slope) else None,
            )
            if pd.notna(change) and abs(change) > float(mc["sensitivity_slope_warn_pct"]):
                rep["warnings"].append(
                    f"Theil-Sen slope for '{variant}' differs from main by {change:.1f}%"
                )

    for variant, info in details.items():
        s = info["summary"]
        out["cagr"][variant] = dict(
            status=s["cagr_status"],
            cagr_pct_per_year=s["cagr_pct_per_year"],
            start_month=s["cagr_start_month"],
            end_month=s["cagr_end_month"],
            elapsed_months=s["cagr_elapsed_months"],
        )
        if s["cagr_status"] != "computed":
            rep["warnings"].append(f"{variant}: CAGR {s['cagr_status']}")

        rolling = details[variant]["rolling_summary"]
        full_slope = s["theil_sen_slope_gwh_day_per_month"]
        out["rolling_window_comparison"][variant] = {}
        for window, r in rolling.items():
            med = r["median_slope"]
            diff = ((med - full_slope) / abs(full_slope) * 100.0
                    if med is not None and full_slope is not None and abs(full_slope) > 1e-12
                    else None)
            out["rolling_window_comparison"][variant][window] = dict(
                n_estimates=r["n_estimates"], median_slope=med,
                median_slope_change_pct_vs_full=diff,
                min_slope=r["min_slope"], max_slope=r["max_slope"],
            )
            if r["n_estimates"] == 0:
                rep["warnings"].append(
                    f"{variant}: no valid {window}-month rolling slope estimates"
                )

    return out


# ---- figures -----------------------------------------------------------------
def _plt(cfg: dict):
    import matplotlib
    matplotlib.use(cfg.get("run", {}).get("matplotlib_backend", "Agg"))
    import matplotlib.pyplot as plt
    return plt


def _style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.grid(axis="y", alpha=0.2, linewidth=0.6)


def make_figures(feat: pd.DataFrame, details: dict, summary: pd.DataFrame,
                 mc: dict, cfg: dict, run_dir: Path) -> list[Path]:
    plt = _plt(cfg)
    dpi = int(mc.get("figure_dpi", cfg.get("run", {}).get("figure_dpi", 150)))
    figsize = tuple(mc.get("figure_size", (10, 4.5)))
    primary = "main" if "main" in details else next(iter(details))
    d = details[primary]
    values = d["values"]
    monthly = d["monthly"]
    fit = d["fit"]
    summary_row = summary.loc[summary["variant"] == primary].iloc[0]
    paths = []

    # 1. Long-term robust trend (retrospective full-sample fit).
    fig, ax = plt.subplots(figsize=figsize)
    ax.plot(values.index, values, color="#2b6a83", lw=1.15, label="Observed consumption")
    if fit is not None:
        ax.plot(monthly.index, monthly["trend_estimate_gwh_per_day"],
                color="#d9923b", lw=2.0, label="Theil-Sen trend")
        ax.text(
            0.01, 0.98,
            f"Slope: {fit['slope']:.4f} GWh/day/month\n"
            f"{int(mc['confidence_level'] * 100)}% slope CI: "
            f"[{fit['slope_ci_low']:.4f}, {fit['slope_ci_high']:.4f}]",
            transform=ax.transAxes, va="top", fontsize=8,
        )
    ax.set_title("Long-term consumption trend (per-day series)")
    ax.set_ylabel("Consumption (GWh/day)")
    ax.legend(frameon=False, fontsize=8)
    _style(ax)
    fig.tight_layout()
    p = run_dir / "figures" / f"{NAME}_trend.png"
    fig.savefig(p, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    paths.append(p)

    # 2. Year-over-year growth and rate acceleration.
    fig, axes = plt.subplots(2, 1, figsize=(figsize[0], figsize[1] * 1.45), sharex=True)
    axes[0].plot(monthly.index, monthly["yoy_growth_pct"], color="#2b6a83", lw=1.0)
    axes[0].axhline(0, color="black", lw=0.8)
    axes[0].set_ylabel("YoY growth (%)")
    axes[0].set_title("Year-over-year consumption growth")
    axes[1].plot(monthly.index, monthly["yoy_growth_acceleration_pp"], color="#d9923b", lw=1.0)
    axes[1].axhline(0, color="black", lw=0.8)
    axes[1].set_ylabel("Change in YoY rate (pp)")
    axes[1].set_title("Growth-rate acceleration (month-to-month change in YoY rate)")
    for ax in axes:
        _style(ax)
    fig.tight_layout()
    p = run_dir / "figures" / f"{NAME}_yoy.png"
    fig.savefig(p, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    paths.append(p)

    # 3. Detrended residuals (retrospective, based on the full-sample line).
    fig, ax = plt.subplots(figsize=figsize)
    resid = monthly["detrended_residual_gwh_per_day"]
    ax.plot(monthly.index, resid, color="#2b6a83", lw=1.0)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_title("Detrended consumption residuals (retrospective)")
    ax.set_ylabel("Observed minus trend (GWh/day)")
    _style(ax)
    fig.tight_layout()
    p = run_dir / "figures" / f"{NAME}_residuals.png"
    fig.savefig(p, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    paths.append(p)

    # 4. Trailing robust slopes. Estimates at month t use no observations after t.
    fig, ax = plt.subplots(figsize=figsize)
    plotted = 0
    for window in sorted({int(w) for w in mc["rolling_windows"]}):
        col = f"rolling_slope_{window}m_gwh_day_per_month"
        if col in monthly and monthly[col].notna().any():
            ax.plot(monthly.index, monthly[col], lw=1.0, label=f"Trailing {window} months")
            plotted += 1
    if fit is not None:
        ax.axhline(fit["slope"], color="black", lw=1.0, ls="--", label="Full-sample slope")
    ax.axhline(0, color="grey", lw=0.7)
    ax.set_title("Rolling Theil-Sen slopes (trailing windows)")
    ax.set_ylabel("Slope (GWh/day/month)")
    if plotted or fit is not None:
        ax.legend(frameon=False, fontsize=8)
    _style(ax)
    fig.tight_layout()
    p = run_dir / "figures" / f"{NAME}_rolling_slopes.png"
    fig.savefig(p, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    paths.append(p)
    return paths


# ---- reporting ----------------------------------------------------------------
def print_summary(rep: dict):
    line = "=" * 70
    print(f"\n{line}\nMODULE 05 - {rep['status']}\n{line}")
    if rep.get("run_id"):
        print(f"Run folder: {rep['run_id']}")
    for row in rep.get("variant_summaries", []):
        slope = row.get("theil_sen_slope_gwh_day_per_month")
        cagr = row.get("cagr_pct_per_year")
        slope_text = f"{slope:.5f}" if slope is not None else "n/a"
        cagr_text = f"{cagr:.2f}%" if cagr is not None else "n/a"
        print(f"  {row['variant']:14s} n={row['n_observed']:4d}  "
              f"Theil-Sen={slope_text} GWh/day/month  CAGR={cagr_text}")
    if rep.get("truncation_test"):
        print(f"Time-safe feature check: {rep['truncation_test']['status']}")
    for kind in ("errors", "warnings"):
        if rep.get(kind):
            print(f"\n{kind.upper()}:")
            for item in rep[kind]:
                print(f"  - {item}")
    if rep.get("outputs"):
        print("\nOutputs:")
        for path in rep["outputs"]:
            print(f"  {path}")


def run(config_path, run_id=None, module_cfg=None):
    started = now_utc()
    mc = {**MODULE_CONFIG, **(module_cfg or {})}
    rep = {"stage": STAGE, "status": "FAILED", "errors": [], "warnings": []}
    run_dir = manifest = manifest_path = None
    outputs: list[Path] = []

    try:
        cfg, root, _ = load_config(config_path)
        run_dir = find_run(resolve(root, cfg["run"]["output_root"]), run_id)
        manifest_path, manifest = read_manifest(run_dir, cfg)
        check_previous_stages(manifest)
        rep["run_id"] = run_dir.name

        for sub in ("features", "figures", "metrics"):
            (run_dir / sub).mkdir(parents=True, exist_ok=True)

        feat = load_features(run_dir)
        unknown = [v for v in mc["variants"] if v not in VARIANTS]
        if unknown:
            raise StageFailure(f"Unknown variant(s) in MODULE_CONFIG: {unknown}")
        if not mc["variants"]:
            raise StageFailure("MODULE_CONFIG variants cannot be empty")

        monthly, summary, details = build_variants(feat, mc)
        rep["validation"] = validation(summary, details, mc, rep)
        rep["truncation_test"] = truncation_test(feat, mc)
        if rep["truncation_test"]["status"] == "FAILED":
            rep["errors"].append("Time-safe feature check failed")
            raise StageFailure("")

        # A retrospective trend is reported only when the configured history
        # threshold is met. The remaining growth columns are still exported.
        insufficient = [v for v, d in details.items() if d["fit"] is None]
        for variant in insufficient:
            rep["warnings"].append(
                f"{variant}: fewer than {mc['min_trend_obs']} observed months; "
                "full-sample Theil-Sen trend not estimated"
            )
        if insufficient:
            rep["status"] = "PARTIAL"
        else:
            rep["status"] = "SUCCEEDED"

        if "main" in details:
            rep["primary_variant"] = "main"
        else:
            rep["primary_variant"] = mc["variants"][0]
        rep["module_config"] = mc
        rep["variant_summaries"] = (
            summary.astype(object).where(pd.notna(summary), None).to_dict(orient="records")
        )
        rep["interpretation_notes"] = [
            "Theil-Sen full-sample trend and detrended residuals are retrospective descriptions, not forecasts.",
            "YoY growth and trailing rolling slopes are time-safe: only current and previous observations are used.",
            "CAGR compares the first and last valid observations from the same calendar month and uses actual elapsed calendar months.",
            "Slope confidence intervals refer to the Theil-Sen slope, not a pointwise prediction interval.",
            "All consumption levels and slopes use GWh/day because stage 02 provides per-day features.",
        ]

        feature_path = run_dir / "features" / f"{NAME}.csv"
        summary_path = run_dir / "features" / f"{NAME}_summary.csv"
        monthly.to_csv(feature_path, index=False, date_format="%Y-%m-%d")
        summary.to_csv(summary_path, index=False)
        figure_paths = make_figures(feat, details, summary, mc, cfg, run_dir)
        outputs = [feature_path, summary_path] + figure_paths
        rep["outputs"] = [str(p) for p in outputs]

    except StageFailure as exc:
        if str(exc):
            rep["errors"].append(str(exc))
        rep["status"] = "FAILED"
    except (KeyError, ValueError, TypeError, OSError) as exc:
        rep["errors"].append(f"{type(exc).__name__}: {exc}")
        rep["status"] = "FAILED"

    rep["started_at"], rep["finished_at"] = started, now_utc()
    if run_dir is None:
        print_summary(rep)
        return 1

    metrics_path = run_dir / "metrics" / f"{NAME}.json"
    metrics_path.write_text(json.dumps(rep, indent=2, default=json_default), encoding="utf-8")
    outputs.append(metrics_path)
    if manifest is not None and manifest_path is not None:
        manifest.setdefault("stages", {})[STAGE] = dict(
            status=rep["status"],
            started_at=started,
            finished_at=rep["finished_at"],
            warnings=rep["warnings"],
            errors=rep["errors"],
            primary_variant=rep.get("primary_variant"),
            time_safe_feature_check=rep.get("truncation_test", {}).get("status"),
            outputs=[str(p) for p in outputs],
        )
        manifest_path.write_text(json.dumps(manifest, indent=2, default=json_default),
                                 encoding="utf-8")
    print_summary(rep)
    return 0 if rep["status"] != "FAILED" else 1


# ---- synthetic self-tests ----------------------------------------------------
def run_self_tests() -> int:
    """Small deterministic tests; no STEG data or project run folder required."""
    tests = []

    def check(name, condition, detail=""):
        tests.append((name, bool(condition), detail))

    idx = pd.date_range("2000-01-01", periods=180, freq="MS", name="month")
    t = np.arange(len(idx), dtype=float)
    rng = np.random.default_rng(2026)
    # Positive trend plus seasonal structure and modest noise.
    base = 100.0 + 0.35 * t + 5.0 * np.sin(2 * np.pi * t / 12) + rng.normal(0, 0.4, len(t))
    series = pd.Series(base, index=idx)

    # 1. Theil-Sen recovers a positive trend despite an extreme interior outlier.
    contaminated = series.copy()
    contaminated.iloc[80] += 100.0
    fit = _theil_sen(contaminated, 36, 0.95)
    check("Theil-Sen positive slope under interior outlier",
          fit is not None and fit["slope"] > 0.30 and fit["slope"] < 0.40,
          f"estimated slope={None if fit is None else fit['slope']}")

    # 2. YoY growth is aligned to exactly 12 calendar months.
    mc = {**MODULE_CONFIG, "variants": ["main"], "rolling_windows": [36, 60],
          "rolling_min_obs": 24, "rolling_min_fraction": 0.75}
    growth = _monthly_features(series, _theil_sen(series, 36, 0.95), mc)
    expected = (series.iloc[12] / series.iloc[0] - 1.0) * 100.0
    check("YoY compares the same month one year earlier",
          np.isclose(growth["yoy_growth_pct"].iloc[12], expected),
          f"calculated={growth['yoy_growth_pct'].iloc[12]:.4f}, expected={expected:.4f}")

    # 3. CAGR uses elapsed months, not number of non-missing rows.
    cagr = _cagr(series, 12)
    # The series begins in January; compare January 2000 with January 2014.
    expected_cagr = ((series.iloc[168] / series.iloc[0]) ** (12 / 168) - 1) * 100
    check("CAGR annualization uses elapsed calendar months",
          cagr["cagr_status"] == "computed" and cagr["cagr_end_month"] == "2014-01"
          and np.isclose(cagr["cagr_pct_per_year"], expected_cagr),
          f"calculated={cagr['cagr_pct_per_year']:.4f}, expected={expected_cagr:.4f}")

    # 4. Invalid/masked observations remain missing and are not interpolated.
    with_gap = series.copy()
    with_gap.iloc[50] = np.nan
    gap_features = _monthly_features(with_gap, _theil_sen(with_gap, 36, 0.95), mc)
    check("Missing month remains missing in the feature output",
          pd.isna(gap_features["consumption_gwh_per_day"].iloc[50]) and
          pd.isna(gap_features["detrended_residual_gwh_per_day"].iloc[50]))

    # 5. Trailing slope is invariant to appending future observations.
    slope_full = _rolling_theil_sen(series, 36, 27, 1, 0.95)
    prefix = series.iloc[:120]
    slope_prefix = _rolling_theil_sen(prefix, 36, 27, 1, 0.95)
    check("Trailing slopes do not use future observations",
          np.allclose(slope_prefix.to_numpy(), slope_full.iloc[:120].to_numpy(),
                      equal_nan=True, rtol=1e-9, atol=1e-10))

    # 6. CAGR is deliberately suppressed for non-positive endpoints.
    nonpositive = series.copy()
    nonpositive.iloc[0] = 0.0
    bad_cagr = _cagr(nonpositive, 12)
    check("CAGR rejects non-positive endpoints", bad_cagr["cagr_status"].startswith("non-positive"))

    # 7. Growth acceleration is the first difference of YoY percentage growth.
    check("Growth acceleration is a difference in percentage points",
          np.isclose(growth["yoy_growth_acceleration_pp"].iloc[13],
                     growth["yoy_growth_pct"].iloc[13] - growth["yoy_growth_pct"].iloc[12],
                     equal_nan=True))

    failed = [name for name, passed, _ in tests if not passed]
    print("\n" + "=" * 70 + "\nMODULE 05 - SYNTHETIC SELF-TESTS\n" + "=" * 70)
    for name, passed, detail in tests:
        print(f"{'PASS' if passed else 'FAIL'}  {name}" + (f" ({detail})" if detail else ""))
    print(f"\n{len(tests) - len(failed)}/{len(tests)} tests passed")
    return 1 if failed else 0


def main():
    ap = argparse.ArgumentParser(description="Module 05: robust trend and growth analysis")
    ap.add_argument("--config", default=str(MODELS / "config.yaml"),
                    help="path to the shared project config.yaml")
    ap.add_argument("--run-id", default=None, help="default: newest run folder")
    ap.add_argument("--self-test", action="store_true",
                    help="run deterministic synthetic-data tests without project data")
    args = ap.parse_args()
    if args.self_test:
        sys.exit(run_self_tests())
    sys.exit(run(args.config, args.run_id))


if __name__ == "__main__":
    main()
