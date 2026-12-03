#!/usr/bin/env python3
"""Module 11 - retrospective change-point detection for monthly electricity demand.

Reads
    features/feature_base.csv from a completed Stage 02 run.

Writes
    features/change_point_detection.csv              monthly input/adjustment/segment features
    features/change_point_detection_breaks.csv       estimated change points and effect sizes
    features/change_point_detection_sensitivity.csv  penalty/minimum-length sensitivity grid
    figures/change_point_detection.png
    figures/change_point_detection_sensitivity.png
    figures/change_point_detection_null.png
    metrics/change_point_detection.json
and updates run_manifest.json.

Method
    1. Convert monthly GWh to GWh/day (Stage 02 already provides this).
    2. Remove the recurring annual seasonal component using robust STL.
    3. Apply penalized optimal segmentation (PELT with linear-regression segment
       cost) to the seasonally adjusted series. Missing months are not compressed;
       short internal gaps may be interpolated for segmentation only, while long
       gaps split the series into independent blocks.
    4. Report break dates, pre/post slopes, level discontinuity, parameter
       sensitivity, and a moving-block-bootstrap null diagnostic.

This is a retrospective diagnostic, not a forecasting model or a causal test.
Genuine flagged observations in the primary series are retained; Module 11 does
not automatically remove them. The separate sensitivity series follows the
quality policy already applied by Stages 01-02.

Run from the Behavior folder:
    python models/criterion_modules/change_point_detection.py [--run-id RUN_ID]
    python models/criterion_modules/change_point_detection.py --self-test
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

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

STAGE = "11_change_point_detection"
NAME = "change_point_detection"

MODULE_CONFIG = dict(
    variants=["main", "sensitivity", "covid_masked"],
    primary_variant="main",
    min_observations=60,
    min_segment_months=24,
    penalty_multiplier=1.0,
    penalty_sensitivity=[0.5, 1.0, 2.0],
    min_segment_sensitivity=[24, 36],
    robustness_match_window_months=6,
    # Robust STL settings; aligned with the shared STL defaults.
    seasonal_period=12,
    seasonal_window=13,
    robust_stl=True,
    stl_inner_iter=2,
    stl_outer_iter=1,
    # Short isolated missing runs can be interpolated for the segmentation fit;
    # longer gaps split the series and are never bridged.
    max_interpolated_gap_months=2,
    null_simulations=99,
    bootstrap_block_months=6,
    source_change_tolerance_months=2,
    figure_dpi=150,
    figure_size=(11, 5),
)

VARIANTS = {
    "main": ("value_per_day", False),
    "sensitivity": ("value_per_day_sensitivity", False),
    "covid_masked": ("value_per_day", True),
}
REQUIRED = ["value_per_day", "in_covid_window"]


def _as_bool(series: pd.Series, name: str) -> pd.Series:
    if pd.api.types.is_bool_dtype(series):
        return series.fillna(False).astype(bool)
    mapping = {"true": True, "1": True, "yes": True, "y": True,
               "false": False, "0": False, "no": False, "n": False}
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
        raise StageFailure(f"No feature_base.csv in {run_dir}: run Stage 02 first")
    try:
        feat = pd.read_csv(path, parse_dates=["month"])
    except (ValueError, pd.errors.ParserError) as exc:
        raise StageFailure(f"Could not read feature_base.csv: {exc}") from exc
    if "month" not in feat.columns:
        raise StageFailure("feature_base.csv lacks required column 'month'")
    missing = [c for c in REQUIRED if c not in feat.columns]
    if missing:
        raise StageFailure(f"feature_base.csv lacks required column(s): {missing}")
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
    feat["in_covid_window"] = _as_bool(feat["in_covid_window"], "in_covid_window")
    for col in ("value_per_day", "value_per_day_sensitivity"):
        if col in feat.columns:
            feat[col] = pd.to_numeric(feat[col], errors="coerce").astype(float)
            bad = feat[col].notna() & ~np.isfinite(feat[col])
            if bad.any():
                raise StageFailure(f"feature_base.csv column '{col}' contains non-finite values")
    return feat


def module_settings(cfg: dict) -> dict:
    s = dict(MODULE_CONFIG)
    s["variants"] = list(MODULE_CONFIG["variants"])
    quality = (cfg.get("quality") or {}).get("sensitivity_run") or {}
    if not quality.get("enabled", True):
        s["variants"] = [v for v in s["variants"] if v != "sensitivity"]
    s.update(cfg.get("change_point") or {})
    return s


def variant_series(feat: pd.DataFrame, variant: str) -> pd.Series:
    if variant not in VARIANTS:
        raise StageFailure(f"Unknown variant '{variant}' in change_point settings")
    column, mask_covid = VARIANTS[variant]
    if column not in feat.columns:
        raise StageFailure(f"feature_base.csv lacks '{column}', needed for variant '{variant}'")
    values = feat[column].astype(float).copy()
    if mask_covid:
        values.loc[feat["in_covid_window"]] = np.nan
    values.name = variant
    return values


def _stl_adjust(values: pd.Series, settings: dict) -> tuple[pd.Series, pd.Series, int]:
    """Robust STL by long-gap-separated block; never fit across a long gap."""
    from statsmodels.tsa.seasonal import STL

    min_obs = int(settings["min_observations"])
    total_valid = int(values.notna().sum())
    if total_valid < min_obs:
        raise StageFailure(
            f"only {total_valid} observed months; need at least {min_obs}"
        )
    period = int(settings["seasonal_period"])
    seasonal = int(settings["seasonal_window"])
    if period < 2 or seasonal < 7 or seasonal % 2 == 0:
        raise StageFailure("STL requires seasonal_period >= 2 and an odd seasonal_window >= 7")

    # First fill only complete short internal gaps. Longer gaps remain missing
    # and split the STL fit into separate chronological blocks.
    fit_series, _ = _fill_short_gaps(
        values, int(settings["max_interpolated_gap_months"])
    )
    fit_blocks = _contiguous_blocks(fit_series)
    adjusted = pd.Series(np.nan, index=values.index, dtype=float)
    trend = pd.Series(np.nan, index=values.index, dtype=float)
    n_stl_gaps = 0
    n_fitted_blocks = 0

    for a, b in fit_blocks:
        block = values.iloc[a:b]
        valid = block.dropna()
        if len(valid) < min_obs:
            continue
        span_index = pd.date_range(valid.index.min(), valid.index.max(), freq="MS")
        span = block.reindex(span_index).astype(float)
        fit_input = span.interpolate(method="time", limit_area="inside")
        if fit_input.isna().any():
            continue
        fit = STL(
            fit_input,
            period=period,
            seasonal=seasonal,
            robust=bool(settings["robust_stl"]),
        ).fit(inner_iter=int(settings["stl_inner_iter"]),
              outer_iter=int(settings["stl_outer_iter"]))
        adjusted_block = (fit.trend + fit.resid).reindex(span_index)
        trend_block = fit.trend.reindex(span_index)
        observed_here = span.notna()
        adjusted.loc[span_index] = adjusted_block.where(observed_here)
        trend.loc[span_index] = trend_block.where(observed_here)
        n_stl_gaps += int(span.isna().sum())
        n_fitted_blocks += 1

    if n_fitted_blocks == 0:
        raise StageFailure(
            "no contiguous block has enough observations for seasonal adjustment "
            f"(minimum {min_obs} months)"
        )
    return adjusted, trend, n_stl_gaps


def _fill_short_gaps(series: pd.Series, max_gap: int) -> tuple[pd.Series, pd.Series]:
    """Fill complete short interior gaps, never partially filling a long gap."""
    out = series.astype(float).copy()
    original_missing = out.isna().to_numpy()
    imputed = pd.Series(False, index=series.index)
    if max_gap <= 0 or not original_missing.any():
        return out, imputed
    interpolated = series.astype(float).interpolate(method="time", limit_area="inside")
    n = len(series)
    i = 0
    while i < n:
        if not original_missing[i]:
            i += 1
            continue
        start = i
        while i < n and original_missing[i]:
            i += 1
        end = i  # missing run is [start, end)
        run_length = end - start
        bounded = start > 0 and end < n and not original_missing[start-1] and not original_missing[end]
        if bounded and run_length <= int(max_gap):
            out.iloc[start:end] = interpolated.iloc[start:end]
            imputed.iloc[start:end] = True
    return out, imputed


def _contiguous_blocks(series: pd.Series) -> list[tuple[int, int]]:
    valid = series.notna().to_numpy()
    blocks: list[tuple[int, int]] = []
    start = None
    for i, ok in enumerate(valid):
        if ok and start is None:
            start = i
        if start is not None and (not ok or i == len(valid) - 1):
            end = i if ok and i == len(valid) - 1 else i - 1
            blocks.append((start, end + 1))
            start = None
    return blocks


def _prefix_sums(y: np.ndarray) -> tuple[np.ndarray, ...]:
    x = np.arange(len(y), dtype=float)
    return tuple(np.concatenate(([0.0], np.cumsum(z))) for z in
                 (np.ones(len(y)), x, x*x, y, y*y, x*y))


def _segment_cost(prefix: tuple[np.ndarray, ...], start: int, end: int) -> float:
    """RSS for a linear regression within [start, end), in O(1) time."""
    pn, px, pxx, py, pyy, pxy = prefix
    n = pn[end] - pn[start]
    if n <= 2:
        return 0.0
    sx = px[end] - px[start]
    sxx = pxx[end] - pxx[start]
    sy = py[end] - py[start]
    syy = pyy[end] - pyy[start]
    sxy = pxy[end] - pxy[start]
    centered_xx = sxx - sx * sx / n
    centered_xy = sxy - sx * sy / n
    centered_yy = syy - sy * sy / n
    if centered_xx <= 1e-12:
        return max(0.0, centered_yy)
    return max(0.0, centered_yy - centered_xy * centered_xy / centered_xx)


def _robust_noise_scale(y: np.ndarray) -> float:
    """Robust one-step noise estimate; a few breaks do not dominate the MAD."""
    if len(y) < 3:
        return float(np.std(y, ddof=1)) if len(y) > 1 else 1.0
    d = np.diff(y)
    med = float(np.median(d))
    mad = float(np.median(np.abs(d - med)))
    sigma = 1.4826 * mad / np.sqrt(2.0)
    if not np.isfinite(sigma) or sigma <= 1e-10:
        sigma = float(np.std(d, ddof=1) / np.sqrt(2.0)) if len(d) > 1 else 1.0
    return max(sigma, 1e-6)


def pelt_linear(y: np.ndarray, min_segment: int, penalty: float) -> dict:
    """PELT optimal partitioning with piecewise-linear regression segment cost.

    Time complexity is quadratic in the worst case. For the project's 207-month
    series, the exact implementation is inexpensive and avoids approximation.
    The pruning inequality uses K=0 because splitting a linear-regression RSS
    segment cannot increase the sum of its two child RSS costs.
    """
    y = np.asarray(y, dtype=float)
    n = len(y)
    min_segment = int(min_segment)
    if n < 2 * min_segment:
        return dict(change_indices=[], rss_single=_segment_cost(_prefix_sums(y), 0, n),
                    rss_segmented=_segment_cost(_prefix_sums(y), 0, n),
                    objective=None, n_segments=1)
    if not np.isfinite(y).all():
        raise ValueError("pelt_linear expects a finite contiguous block")
    prefix = _prefix_sums(y)
    F = np.full(n + 1, np.inf, dtype=float)
    previous = np.full(n + 1, -1, dtype=int)
    F[0] = -float(penalty)
    candidates = [0]

    for end in range(min_segment, n + 1):
        eligible = [s for s in candidates if end - s >= min_segment and np.isfinite(F[s])]
        if not eligible:
            continue
        costs = np.array([F[s] + _segment_cost(prefix, s, end) + penalty for s in eligible])
        best_pos = int(np.argmin(costs))
        F[end] = float(costs[best_pos])
        previous[end] = int(eligible[best_pos])

        # PELT pruning, K=0. A start point dominated at 'end' cannot improve a
        # future partition under the sub-additive linear-regression RSS cost.
        # Keep recent candidate starts that have not yet reached the minimum
        # segment length; they are not eligible now but may be eligible later.
        too_recent = [s for s in candidates if end - s < min_segment]
        kept = []
        for s in eligible:
            if F[s] + _segment_cost(prefix, s, end) < F[end] - 1e-12:
                kept.append(s)
        candidates = too_recent + kept
        if np.isfinite(F[end]):
            candidates.append(end)

    if previous[n] < 0:
        # Exact no-break fallback for a block too short to form a valid partition.
        rss = _segment_cost(prefix, 0, n)
        return dict(change_indices=[], rss_single=rss, rss_segmented=rss,
                    objective=rss, n_segments=1)

    boundaries = [n]
    cursor = n
    while cursor > 0:
        cursor = int(previous[cursor])
        if cursor < 0:
            raise RuntimeError("PELT backtracking failed")
        boundaries.append(cursor)
    boundaries = sorted(set(boundaries))
    changes = [int(x) for x in boundaries[1:-1]]
    rss_single = _segment_cost(prefix, 0, n)
    rss_segmented = sum(_segment_cost(prefix, a, b)
                        for a, b in zip(boundaries[:-1], boundaries[1:]))
    return dict(change_indices=changes, rss_single=float(rss_single),
                rss_segmented=float(rss_segmented), objective=float(F[n]),
                n_segments=len(boundaries) - 1)


def _line_fit(y: np.ndarray, start: int, end: int) -> tuple[float, float]:
    x = np.arange(start, end, dtype=float)
    vals = np.asarray(y[start:end], dtype=float)
    if len(vals) < 2:
        return np.nan, np.nan
    slope, intercept = np.polyfit(x, vals, 1)
    return float(slope), float(intercept)


def _fit_one_block(y: np.ndarray, min_segment: int, multiplier: float) -> dict:
    sigma = _robust_noise_scale(y)
    penalty = float(multiplier) * sigma**2 * np.log(max(len(y), 3))
    result = pelt_linear(y, min_segment=min_segment, penalty=penalty)
    result.update(noise_sigma=sigma, penalty=penalty, penalty_multiplier=float(multiplier))
    return result


def _month_distance(a: pd.Timestamp, b: pd.Timestamp) -> int:
    return abs((a.year - b.year) * 12 + (a.month - b.month))


def _nearest_source_change(date: pd.Timestamp, source_dates: list[pd.Timestamp], tolerance: int):
    if not source_dates:
        return None, None, False
    nearest = min(source_dates, key=lambda d: _month_distance(date, d))
    distance = _month_distance(date, nearest)
    return nearest.strftime("%Y-%m"), int(distance), bool(distance <= tolerance)


def _variant_analysis(values: pd.Series, variant: str, settings: dict,
                      source_dates: list[pd.Timestamp]) -> tuple[pd.DataFrame, list[dict], dict]:
    adjusted, trend, n_stl_gaps = _stl_adjust(values, settings)
    adjusted_for_fit, imputed = _fill_short_gaps(
        adjusted, int(settings["max_interpolated_gap_months"])
    )
    blocks = _contiguous_blocks(adjusted_for_fit)
    if not blocks:
        raise StageFailure(f"variant '{variant}' has no usable adjusted observations")

    min_seg = int(settings["min_segment_months"])
    multiplier = float(settings["penalty_multiplier"])
    monthly = pd.DataFrame(index=values.index)
    monthly["consumption_gwh_per_day"] = values
    monthly["stl_trend_gwh_per_day"] = trend
    monthly["seasonally_adjusted_gwh_per_day"] = adjusted
    monthly["segmentation_input_gwh_per_day"] = adjusted_for_fit
    monthly["imputed_for_segmentation"] = imputed
    monthly["block_id"] = pd.Series(pd.NA, index=values.index, dtype="Int64")
    monthly["segment_id"] = pd.Series(pd.NA, index=values.index, dtype="Int64")
    monthly["detected_break"] = False

    breaks: list[dict] = []
    block_details = []
    total_observed = int(values.notna().sum())
    for block_no, (a, b) in enumerate(blocks, start=1):
        y = adjusted_for_fit.iloc[a:b].to_numpy(dtype=float)
        dates = adjusted_for_fit.index[a:b]
        if len(y) < min_seg:
            block_details.append(dict(block=block_no, start_month=dates[0].strftime("%Y-%m"),
                                      end_month=dates[-1].strftime("%Y-%m"), n_months=len(y),
                                      status="TOO_SHORT_FOR_SEGMENTATION"))
            continue
        base = _fit_one_block(y, min_seg, multiplier)
        boundaries = [0] + base["change_indices"] + [len(y)]
        monthly.iloc[a:b, monthly.columns.get_loc("block_id")] = block_no
        for seg_id, (s, e) in enumerate(zip(boundaries[:-1], boundaries[1:]), start=1):
            monthly.iloc[a+s:a+e, monthly.columns.get_loc("segment_id")] = seg_id
        for cp_local in base["change_indices"]:
            cp_pos = a + cp_local
            cp_date = values.index[cp_pos]
            pre_start = a + boundaries[boundaries.index(cp_local)-1]
            post_end = a + boundaries[boundaries.index(cp_local)+1]
            pre_slope, pre_intercept = _line_fit(adjusted_for_fit.to_numpy(), pre_start, cp_pos)
            post_slope, post_intercept = _line_fit(adjusted_for_fit.to_numpy(), cp_pos, post_end)
            pre_at_break = pre_intercept + pre_slope * cp_pos
            post_at_break = post_intercept + post_slope * cp_pos
            level_shift = float(post_at_break - pre_at_break)
            pre_level = float(pre_at_break)
            source_month, source_distance, near_source = _nearest_source_change(
                cp_date, source_dates, int(settings["source_change_tolerance_months"])
            )
            monthly.iloc[cp_pos, monthly.columns.get_loc("detected_break")] = True
            breaks.append(dict(
                variant=variant,
                block=block_no,
                break_month=cp_date.strftime("%Y-%m"),
                pre_start_month=values.index[pre_start].strftime("%Y-%m"),
                pre_end_month=values.index[cp_pos-1].strftime("%Y-%m"),
                post_start_month=values.index[cp_pos].strftime("%Y-%m"),
                post_end_month=values.index[post_end-1].strftime("%Y-%m"),
                n_pre_months=int(cp_pos-pre_start),
                n_post_months=int(post_end-cp_pos),
                pre_slope_gwh_day_per_year=float(pre_slope*12.0),
                post_slope_gwh_day_per_year=float(post_slope*12.0),
                slope_change_gwh_day_per_year=float((post_slope-pre_slope)*12.0),
                estimated_level_shift_gwh_per_day=level_shift,
                estimated_level_shift_pct=float(100.0*level_shift/pre_level) if abs(pre_level)>1e-12 else np.nan,
                nearest_known_source_change=source_month,
                source_change_distance_months=source_distance,
                near_known_source_change=near_source,
                source_change_caution=("possible source/provenance transition; do not automatically interpret as demand change"
                                       if near_source else None),
                penalty_multiplier=multiplier,
                min_segment_months=min_seg,
                penalty=float(base["penalty"]),
                noise_sigma_gwh_per_day=float(base["noise_sigma"]),
            ))
        block_details.append(dict(
            block=block_no, start_month=dates[0].strftime("%Y-%m"),
            end_month=dates[-1].strftime("%Y-%m"), n_months=int(len(y)),
            n_breaks=int(len(base["change_indices"])),
            rss_single=float(base["rss_single"]), rss_segmented=float(base["rss_segmented"]),
            rss_reduction=float(base["rss_single"]-base["rss_segmented"]),
            noise_sigma=float(base["noise_sigma"]), penalty=float(base["penalty"]),
            status="OK" if len(y) >= 2*min_seg else "NO_BREAK_ELIGIBLE"))
    if not breaks:
        # Preserve a useful feature table even when no breakpoint is eligible/detected.
        pass
    summary = dict(
        variant=variant, status="OK", n_months_total=int(len(values)),
        n_observed=total_observed,
        n_observations_seasonally_adjusted=int(adjusted.notna().sum()),
        n_stl_interpolated=int(n_stl_gaps),
        n_short_gap_values_imputed_for_segmentation=int(imputed.sum()),
        n_contiguous_blocks=int(len(blocks)), n_breaks=int(len(breaks)),
        n_blocks_testable=int(sum(b.get("status") == "OK" for b in block_details)),
        first_observed_month=values.dropna().index.min().strftime("%Y-%m"),
        last_observed_month=values.dropna().index.max().strftime("%Y-%m"),
        block_details=block_details,
    )
    monthly.insert(0, "variant", variant)
    return monthly, breaks, summary


def _sensitivity_grid(values: pd.Series, settings: dict) -> tuple[list[dict], list[pd.Timestamp]]:
    adjusted, _, _ = _stl_adjust(values, settings)
    adjusted, _ = _fill_short_gaps(adjusted, int(settings["max_interpolated_gap_months"]))
    blocks = _contiguous_blocks(adjusted)
    penalties = sorted({float(x) for x in settings["penalty_sensitivity"]} |
                       {float(settings["penalty_multiplier"])})
    min_lengths = sorted({int(x) for x in settings["min_segment_sensitivity"]} |
                         {int(settings["min_segment_months"])})
    rows, dates = [], []
    for multiplier, min_seg in itertools.product(penalties, min_lengths):
        found = []
        total_reduction = 0.0
        tested = 0
        for a, b in blocks:
            y = adjusted.iloc[a:b].to_numpy(dtype=float)
            if len(y) < 2*min_seg:
                continue
            result = _fit_one_block(y, min_seg, multiplier)
            tested += 1
            total_reduction += result["rss_single"] - result["rss_segmented"]
            found.extend(adjusted.index[a+i] for i in result["change_indices"])
        dates.extend(found)
        rows.append(dict(
            penalty_multiplier=multiplier, min_segment_months=min_seg,
            n_testable_blocks=tested, n_breaks=len(found),
            break_months=";".join(d.strftime("%Y-%m") for d in found),
            total_rss_reduction=float(total_reduction),
        ))
    return rows, dates


def _circular_block_bootstrap(residual: np.ndarray, length: int, rng: np.random.Generator) -> np.ndarray:
    n = len(residual)
    if n == 0:
        return np.zeros(0)
    length = max(1, min(int(length), n))
    pieces = []
    while sum(len(p) for p in pieces) < n:
        start = int(rng.integers(0, n))
        idx = (start + np.arange(length)) % n
        pieces.append(residual[idx])
    return np.concatenate(pieces)[:n]


def bootstrap_null_test(values: pd.Series, adjusted: pd.Series, settings: dict,
                        seed: int) -> dict:
    """Block-bootstrap check against a no-break linear-trend null.

    It is a diagnostic p-value, not a confirmatory test: the null trend is
    estimated on the same retrospective series and the sample is short.
    """
    sims = int(settings["null_simulations"])
    if sims <= 0:
        return dict(status="DISABLED", simulations=0)
    fit_series = adjusted.dropna()
    if len(fit_series) < 2*int(settings["min_segment_months"]):
        return dict(status="INSUFFICIENT_DATA", simulations=0,
                    n_observed=int(len(fit_series)))
    # Test only if the selected segmentation can be evaluated on one regular
    # block; separate blocks are handled independently and aggregated.
    fit_filled, _ = _fill_short_gaps(adjusted, int(settings["max_interpolated_gap_months"]))
    blocks = _contiguous_blocks(fit_filled)
    usable = [(a, b) for a, b in blocks if b-a >= 2*int(settings["min_segment_months"])]
    if not usable:
        return dict(status="INSUFFICIENT_CONTIGUOUS_DATA", simulations=0)
    min_seg = int(settings["min_segment_months"])
    multiplier = float(settings["penalty_multiplier"])
    prepared = []
    observed_stat = 0.0
    for a, b in usable:
        y = fit_filled.iloc[a:b].to_numpy(dtype=float)
        x = np.arange(len(y), dtype=float)
        slope, intercept = np.polyfit(x, y, 1)
        null_fit = intercept + slope*x
        resid = y-null_fit
        result = _fit_one_block(y, min_seg, multiplier)
        observed_stat += max(0.0, result["rss_single"]-result["rss_segmented"])
        prepared.append((null_fit, resid))
    rng = np.random.default_rng(seed)
    null_stats = np.empty(sims, dtype=float)
    block_len = int(settings["bootstrap_block_months"])
    for bno in range(sims):
        stat = 0.0
        for null_fit, resid in prepared:
            sim_y = null_fit + _circular_block_bootstrap(resid-resid.mean(), block_len, rng)
            sim_result = _fit_one_block(sim_y, min_seg, multiplier)
            stat += max(0.0, sim_result["rss_single"]-sim_result["rss_segmented"])
        null_stats[bno] = stat
    pvalue = float((1 + np.sum(null_stats >= observed_stat)) / (sims + 1))
    return dict(
        status="OK", simulations=sims, observed_rss_reduction=float(observed_stat),
        null_rss_reduction_95th_percentile=float(np.quantile(null_stats, 0.95)),
        empirical_pvalue=pvalue,
        bootstrap_block_months=block_len,
        interpretation="exploratory moving-block-bootstrap diagnostic; not a standalone confirmatory test",
        null_statistics=null_stats.tolist(),
    )


def _robustness_for_breaks(breaks: list[dict], sensitivity_rows: list[dict],
                           all_dates: list[pd.Timestamp], window: int) -> None:
    for br in breaks:
        date = pd.Period(br["break_month"], freq="M")
        support = sum(abs((d.year-date.year)*12 + (d.month-date.month)) <= window
                      for d in all_dates)
        # Count parameter configurations with at least one nearby break, rather
        # than counting multiple breaks from the same configuration twice.
        conf_support = 0
        for row in sensitivity_rows:
            dates = [pd.Period(v, freq="M") for v in row["break_months"].split(";") if v]
            if any(abs((d.year-date.year)*12 + (d.month-date.month)) <= window for d in dates):
                conf_support += 1
        br["robustness_parameter_sets_supporting_break"] = int(conf_support)
        br["robustness_parameter_sets_tested"] = int(len(sensitivity_rows))
        br["robustness_support_fraction"] = float(conf_support/len(sensitivity_rows)) if sensitivity_rows else 0.0
        br["robustness_window_months"] = int(window)


def plot_main(monthly: pd.DataFrame, breaks: list[dict], path: Path, dpi: int, size: tuple):
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=size)
    if len(monthly):
        ax.plot(monthly.index, monthly["seasonally_adjusted_gwh_per_day"],
                lw=1.1, label="Seasonally adjusted observed demand")
        ax.plot(monthly.index, monthly["stl_trend_gwh_per_day"],
                lw=1.0, alpha=0.75, label="STL trend")
        for i, br in enumerate(breaks):
            date = pd.Timestamp(br["break_month"])
            ax.axvline(date, linestyle="--", alpha=0.7,
                       label="Detected break" if i == 0 else None)
            ax.annotate(br["break_month"], (date, ax.get_ylim()[1]),
                        xytext=(3, -12), textcoords="offset points", rotation=90,
                        va="top", fontsize=8)
    ax.set_title("Module 11 — candidate changes in seasonally adjusted demand")
    ax.set_ylabel("GWh per day")
    ax.set_xlabel("Month")
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(path, dpi=dpi)
    plt.close(fig)


def plot_sensitivity(rows: list[dict], path: Path, dpi: int):
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    labels = [f"pen={r['penalty_multiplier']:g}, min={r['min_segment_months']}m" for r in rows]
    counts = [r["n_breaks"] for r in rows]
    ax.bar(np.arange(len(rows)), counts)
    ax.set_xticks(np.arange(len(rows)), labels, rotation=35, ha="right")
    ax.set_ylabel("Detected break count")
    ax.set_title("Change-point sensitivity to penalty and minimum segment length")
    fig.tight_layout()
    fig.savefig(path, dpi=dpi)
    plt.close(fig)


def plot_null(null: dict, path: Path, dpi: int):
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 4.5))
    vals = null.get("null_statistics") or []
    if vals:
        ax.hist(vals, bins=min(20, max(8, int(np.sqrt(len(vals))))), alpha=0.8)
        ax.axvline(null["observed_rss_reduction"], linestyle="--",
                   label=f"Observed improvement; p={null['empirical_pvalue']:.3f}")
        ax.legend()
    else:
        ax.text(0.5, 0.5, f"Null diagnostic: {null.get('status', 'not available')}",
                ha="center", va="center", transform=ax.transAxes)
    ax.set_title("Moving-block-bootstrap no-break diagnostic")
    ax.set_xlabel("Reduction in linear-segment residual sum of squares")
    ax.set_ylabel("Bootstrap count")
    fig.tight_layout()
    fig.savefig(path, dpi=dpi)
    plt.close(fig)


def run(config_path: str | Path, run_id: str | None = None) -> int:
    started = now_utc()
    rep = {"stage": STAGE, "status": "FAILED", "errors": [], "warnings": []}
    run_dir = manifest = manifest_path = None
    try:
        cfg, root, _ = load_config(config_path)
        run_dir = find_run(resolve(root, cfg["run"]["output_root"]), run_id)
        manifest_path, manifest = read_manifest(run_dir, cfg)
        stage2 = manifest.get("stages", {}).get("02_feature_base", {})
        if stage2.get("status") != "SUCCEEDED":
            raise StageFailure(
                f"Stage 02 status is {stage2.get('status')!r}: run feature_base.py first"
            )
        rep["run_id"] = run_dir.name
        feat = load_features(run_dir)
        settings = module_settings(cfg)
        if settings["primary_variant"] not in settings["variants"]:
            raise StageFailure("primary_variant must be included in variants")
        if int(settings["min_observations"]) < 36:
            raise StageFailure("min_observations must be >= 36 for annual STL seasonality")
        if int(settings["min_segment_months"]) < 6:
            raise StageFailure("min_segment_months must be >= 6")
        if float(settings["penalty_multiplier"]) <= 0:
            raise StageFailure("penalty_multiplier must be > 0")
        if int(settings["max_interpolated_gap_months"]) < 0:
            raise StageFailure("max_interpolated_gap_months must be >= 0")

        source_months = (cfg.get("dataset") or {}).get("known_source_changes") or []
        source_dates = []
        for item in source_months:
            parsed = pd.to_datetime(str(item), format="%Y-%m", errors="coerce")
            if pd.notna(parsed):
                source_dates.append(pd.Timestamp(parsed).to_period("M").to_timestamp())

        features_frames, break_rows, sensitivity_rows, summaries = [], [], [], {}
        primary_monthly = None
        primary_sensitivity = []
        primary_all_sensitivity_dates = []
        primary_adjusted = None
        for variant in settings["variants"]:
            try:
                values = variant_series(feat, variant)
                monthly, breaks, summary = _variant_analysis(values, variant, settings, source_dates)
                features_frames.append(monthly)
                break_rows.extend(breaks)
                summaries[variant] = summary
                sens_rows, sens_dates = _sensitivity_grid(values, settings)
                for row in sens_rows:
                    row["variant"] = variant
                sensitivity_rows.extend(sens_rows)
                if variant == settings["primary_variant"]:
                    primary_monthly = monthly
                    primary_sensitivity = sens_rows
                    primary_all_sensitivity_dates = sens_dates
                    primary_adjusted = monthly["seasonally_adjusted_gwh_per_day"]
            except StageFailure as exc:
                summaries[variant] = dict(variant=variant, status="INSUFFICIENT_DATA", reason=str(exc))
                rep["warnings"].append(f"{variant}: {exc}")

        primary = settings["primary_variant"]
        if primary_monthly is None or summaries.get(primary, {}).get("status") != "OK":
            raise StageFailure(
                f"Primary variant '{primary}' could not be analyzed: "
                f"{summaries.get(primary, {}).get('reason', 'no result')}"
            )

        primary_breaks = [b for b in break_rows if b["variant"] == primary]
        primary_sens_rows = [r for r in sensitivity_rows if r.get("variant") == primary]
        _robustness_for_breaks(primary_breaks, primary_sens_rows,
                               primary_all_sensitivity_dates,
                               int(settings["robustness_match_window_months"]))
        # Replace primary break records with their robustness annotations.
        break_rows = [b for b in break_rows if b["variant"] != primary] + primary_breaks

        seed = int((cfg.get("run") or {}).get("seed", 42))
        null = bootstrap_null_test(
            variant_series(feat, primary), primary_adjusted, settings, seed
        )
        if null.get("status") != "OK":
            rep["warnings"].append(f"Null diagnostic: {null.get('status')}")

        features = pd.concat(features_frames).reset_index().rename(columns={"index": "month"})
        break_columns = [
            "variant", "block", "break_month", "pre_start_month", "pre_end_month",
            "post_start_month", "post_end_month", "n_pre_months", "n_post_months",
            "pre_slope_gwh_day_per_year", "post_slope_gwh_day_per_year",
            "slope_change_gwh_day_per_year", "estimated_level_shift_gwh_per_day",
            "estimated_level_shift_pct", "nearest_known_source_change",
            "source_change_distance_months", "near_known_source_change", "source_change_caution",
            "penalty_multiplier", "min_segment_months", "penalty", "noise_sigma_gwh_per_day",
            "robustness_parameter_sets_supporting_break", "robustness_parameter_sets_tested",
            "robustness_support_fraction", "robustness_window_months",
        ]
        breaks_df = pd.DataFrame(break_rows, columns=break_columns)
        sensitivity_df = pd.DataFrame(sensitivity_rows)
        feats_dir = run_dir / "features"
        figs_dir = run_dir / "figures"
        metrics_dir = run_dir / "metrics"
        feats_dir.mkdir(exist_ok=True)
        figs_dir.mkdir(exist_ok=True)
        metrics_dir.mkdir(exist_ok=True)

        features_path = feats_dir / f"{NAME}.csv"
        breaks_path = feats_dir / f"{NAME}_breaks.csv"
        sensitivity_path = feats_dir / f"{NAME}_sensitivity.csv"
        features.to_csv(features_path, index=False)
        breaks_df.to_csv(breaks_path, index=False)
        sensitivity_df.to_csv(sensitivity_path, index=False)

        fig_main = figs_dir / f"{NAME}.png"
        fig_sens = figs_dir / f"{NAME}_sensitivity.png"
        fig_null = figs_dir / f"{NAME}_null.png"
        plot_main(primary_monthly, primary_breaks, fig_main,
                  int(settings["figure_dpi"]), tuple(settings["figure_size"]))
        plot_sensitivity(primary_sens_rows, fig_sens, int(settings["figure_dpi"]))
        plot_null(null, fig_null, int(settings["figure_dpi"]))

        rep.update(
            status="SUCCEEDED",
            primary_variant=primary,
            variants=summaries,
            n_primary_breaks=len(primary_breaks),
            primary_breaks=primary_breaks,
            sensitivity_grid=primary_sens_rows,
            null_diagnostic={k: v for k, v in null.items() if k != "null_statistics"},
            settings_used=settings,
            known_source_changes=[d.strftime("%Y-%m") for d in source_dates],
            methodology={
                "seasonal_adjustment": "robust STL; detected changes are estimated on trend + remainder",
                "segmentation": "PELT penalized optimal partitioning with piecewise-linear least-squares segment cost",
                "penalty": "penalty_multiplier * robust_first_difference_sigma^2 * log(segment_months)",
                "missing_data": "calendar positions preserved; short internal gaps may be interpolated for segmentation; long gaps split the series",
                "flagged_observations": "retained in primary series if Stage 01 kept them; no automatic anomaly masking",
                "source_changes": "candidate break dates within the configured tolerance are annotated, not removed",
                "uncertainty": "robustness is summarized over penalty/minimum-length settings; no formal breakpoint confidence interval is claimed",
                "null_check": "moving-block-bootstrap diagnostic under a no-break linear-trend null; exploratory rather than confirmatory",
                "scope": "retrospective descriptive analysis; not a forecast and not causal attribution",
            },
            outputs=[str(features_path), str(breaks_path), str(sensitivity_path),
                     str(fig_main), str(fig_sens), str(fig_null)],
        )
        if not primary_breaks:
            rep["warnings"].append("No breakpoints were selected under the primary penalty/minimum-length setting")
        if primary_breaks and any(b["near_known_source_change"] for b in primary_breaks):
            rep["warnings"].append(
                "At least one candidate break is near a configured source/provenance change; inspect its annotation before interpreting it"
            )

    except StageFailure as exc:
        if str(exc):
            rep["errors"].append(str(exc))
    except Exception as exc:
        rep["errors"].append(f"{type(exc).__name__}: {exc}")

    rep["started_at"], rep["finished_at"] = started, now_utc()
    if run_dir is not None:
        metrics_dir = run_dir / "metrics"
        metrics_dir.mkdir(exist_ok=True)
        metrics_path = metrics_dir / f"{NAME}.json"
        metrics_path.write_text(json.dumps(rep, indent=2, default=json_default), encoding="utf-8")
        if manifest is not None:
            manifest.setdefault("stages", {})[STAGE] = {
                "status": rep["status"], "started_at": started,
                "finished_at": rep["finished_at"], "warnings": rep["warnings"],
                "errors": rep["errors"], "primary_variant": rep.get("primary_variant"),
                "outputs": rep.get("outputs", []) + [str(metrics_path)],
            }
            manifest_path.write_text(json.dumps(manifest, indent=2, default=json_default), encoding="utf-8")
    print_summary(rep)
    return 0 if rep["status"] == "SUCCEEDED" else 1


def print_summary(rep: dict) -> None:
    print("\n" + "="*70 + f"\nMODULE 11 - {rep['status']}\n" + "="*70)
    if rep.get("run_id"):
        print(f"Run: {rep['run_id']} | primary: {rep.get('primary_variant')}")
    if rep.get("variants"):
        for name, result in rep["variants"].items():
            if result.get("status") == "OK":
                print(f"  {name:18s} observed={result['n_observed']:3d} "
                      f"breaks={result['n_breaks']:2d} blocks={result['n_contiguous_blocks']}")
            else:
                print(f"  {name:18s} {result.get('status')}: {result.get('reason', '')}")
    if rep.get("primary_breaks"):
        print("\nCandidate breaks:")
        for b in rep["primary_breaks"]:
            caution = " [SOURCE CHANGE NEARBY]" if b["near_known_source_change"] else ""
            print(f"  {b['break_month']}: slope change={b['slope_change_gwh_day_per_year']:.4f} "
                  f"GWh/day/year, level shift={b['estimated_level_shift_pct']:.2f}%{caution}")
    for kind in ("errors", "warnings"):
        if rep.get(kind):
            print(f"\n{kind.upper()}:")
            for item in rep[kind]:
                print(f"  - {item}")
    if rep.get("outputs"):
        print("\nOutputs:")
        for path in rep["outputs"]:
            print(f"  {path}")


def synthetic_self_test() -> int:
    rng = np.random.default_rng(271828)
    n = 180
    t = np.arange(n, dtype=float)
    noise = rng.normal(0, 0.7, n)
    # Known level + slope change at month 90.
    y = 30 + 0.025*t + noise
    y[90:] += 4.5 + 0.055*(t[90:]-90)
    fit = _fit_one_block(y, min_segment=24, multiplier=1.0)
    assert fit["change_indices"], f"Expected a detected break; got {fit}"
    assert min(abs(i-90) for i in fit["change_indices"]) <= 5, fit["change_indices"]

    # No-break series should not be assigned a large number of arbitrary breaks.
    y0 = 20 + 0.03*t + rng.normal(0, 0.7, n)
    fit0 = _fit_one_block(y0, min_segment=24, multiplier=2.0)
    assert len(fit0["change_indices"]) <= 1, fit0["change_indices"]

    # Missing chronology is not compressed: a long gap creates separate blocks.
    idx = pd.date_range("2005-01-01", periods=100, freq="MS")
    s = pd.Series(np.linspace(10, 15, 100), index=idx)
    s.iloc[40:55] = np.nan
    filled, _ = _fill_short_gaps(s, max_gap=2)
    blocks = _contiguous_blocks(filled)
    assert len(blocks) == 2 and blocks[0][1] == 40 and blocks[1][0] == 55, blocks

    # A one-month gap can be filled for fit only; the original observed record remains untouched.
    s2 = pd.Series(np.linspace(1, 3, 20), index=pd.date_range("2010-01-01", periods=20, freq="MS"))
    s2.iloc[8] = np.nan
    filled2, imputed2 = _fill_short_gaps(s2, max_gap=2)
    assert filled2.notna().all() and bool(imputed2.iloc[8]) and pd.isna(s2.iloc[8])

    print("Module 11 synthetic self-test: PASS")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Module 11: electricity-demand change-point detection")
    parser.add_argument("--config", default=str(MODELS / "config.yaml"))
    parser.add_argument("--run-id", default=None, help="default: newest run folder")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        raise SystemExit(synthetic_self_test())
    raise SystemExit(run(args.config, args.run_id))


if __name__ == "__main__":
    main()