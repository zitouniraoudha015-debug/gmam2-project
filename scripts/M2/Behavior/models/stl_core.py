#!/usr/bin/env python3
"""Shared robust-STL library. Nothing runs when it is imported.

Every module that needs a trend / seasonal / residual split calls THIS file, so
they all use the same code, the same settings and the same masking rules:

    from stl_core import read_features, decompose, stl_settings, settings_fingerprint
    feat = read_features(run_dir / "features" / "feature_base.csv")
    comp, n_gaps = decompose(feat, "main_full")
    resid = comp.loc[comp["resid_valid"], "resid"]       # residual of observed months

Used by: module 04 (seasonality), 06 (volatility), 07 (temporal dependence),
11 (change points), 12 (anomalies). Modules 03, 05, 08, 09 and 10 do not need STL.

SETTINGS live in STL_DEFAULTS below (not in config.yaml). Each module should write
the settings it used, and settings_fingerprint(), into its metrics JSON so you can
check that every module used the same ones.

RUNS: "<series>_<mode>"
    series  main         value_per_day               (suspect months masked)
            sensitivity  value_per_day_sensitivity   (flagged months masked too)
    mode    full         COVID months kept
            masked       COVID window masked
A masked month is interpolated ONLY so STL can run: it gets no residual
(resid_valid = False) and must never be scored.
"""
import hashlib
import json

import numpy as np
import pandas as pd
from statsmodels.tsa.seasonal import STL        # >>> FROM STL_decompostition.py (same import)

# Same values as CFG in STL_decompostition.py:
#   "period": 12, "seasonal": 13, "robust": True, "inner_iter": 2, "outer_iter": 1
# min_months: fit_stl refuses shorter series.
STL_DEFAULTS = dict(period=12, seasonal=13, robust=True, inner_iter=2, outer_iter=1,
                    min_months=36)
SERIES_COLUMNS = {"main": "value_per_day", "sensitivity": "value_per_day_sensitivity"}
MODES = ("full", "masked")


# =============================================================================
# >>> FROM STL_decompostition.py : fit_stl()  (logic unchanged)
# Robust STL on the span of valid values. Interior gaps are interpolated ONLY to
# let STL run; they are never published as observations.
# Difference: none in the code. The settings it reads (period, seasonal, robust,
# inner_iter, outer_iter, min_months) come from stl_settings() below instead of
# the CFG dict of the M2 script.
# =============================================================================
def fit_stl(s: pd.Series, cfg: dict):
    valid = s.dropna()
    span = s.reindex(pd.date_range(valid.index.min(), valid.index.max(), freq="MS"))
    if len(valid) < cfg["min_months"]:
        raise ValueError(f"only {len(valid)} valid months, need >= {cfg['min_months']}")
    filled = span.interpolate(limit_area="inside").asfreq("MS")
    fit = STL(filled, period=cfg["period"], seasonal=cfg["seasonal"],
              robust=cfg["robust"]).fit(inner_iter=cfg["inner_iter"],
                                        outer_iter=cfg["outer_iter"])
    res = pd.DataFrame({"observed": span, "trend": fit.trend,
                        "seasonal": fit.seasonal, "remainder": fit.resid})
    return res, int(span.isna().sum())


# =============================================================================
# >>> FROM STL_decompostition.py : strength()  (logic unchanged)
# Wang, Smith & Hyndman (2006): max(0, 1 - Var(R) / Var(C + R)), in [0, 1].
# With C = seasonal this is the report's seasonal strength
#   max(0, 1 - Var(residual) / Var(seasonal + residual)).
# =============================================================================
def strength(rem: pd.Series, comp: pd.Series) -> float:
    return float(max(0.0, 1 - rem.var() / (rem + comp).var()))


# =============================================================================
# NEW: settings, series for a run, components
# =============================================================================
def stl_settings(**override):
    """STL_DEFAULTS with optional overrides (e.g. stl_settings(outer_iter=15))."""
    unknown = set(override) - set(STL_DEFAULTS)
    if unknown:
        raise ValueError(f"unknown STL setting(s): {sorted(unknown)}")
    return {**STL_DEFAULTS, **override}


def settings_fingerprint(settings):
    """Short id of the STL parameters (min_months is not part of it)."""
    keys = {k: settings[k] for k in sorted(STL_DEFAULTS) if k != "min_months"}
    return hashlib.sha256(json.dumps(keys, sort_keys=True).encode()).hexdigest()[:10]


def read_features(path):
    """Read feature_base.csv with a month index and proper boolean columns."""
    feat = pd.read_csv(path, parse_dates=["month"]).set_index("month")
    for col in ("is_masked", "is_flagged", "in_covid_window"):
        if col in feat.columns:
            feat[col] = feat[col].astype(bool)
    return feat


def run_names(modes=MODES, include_sensitivity=True):
    series = ["main"] + (["sensitivity"] if include_sensitivity else [])
    return [f"{s}_{m}" for s in series for m in modes]


def run_series(feat, run):
    """Per-day series of a run; months the run masks are NaN."""
    series, _, mode = run.partition("_")
    if series not in SERIES_COLUMNS or mode not in MODES:
        raise ValueError(f"unknown run '{run}': use <{'|'.join(SERIES_COLUMNS)}>_<{'|'.join(MODES)}>")
    column = SERIES_COLUMNS[series]
    if column not in feat.columns:
        raise KeyError(f"feature table has no column '{column}'")
    x = feat[column].copy()
    if mode == "masked":
        x.loc[feat["in_covid_window"].astype(bool)] = np.nan
    x.name = run
    return x


def components(x, settings=None):
    """Fit STL on a per-day series. Returns (components, n_interpolated_months)."""
    res, n_gaps = fit_stl(x, settings or stl_settings())
    res = res.reindex(x.index)
    comp = pd.DataFrame(index=x.index)
    comp["observed_per_day"] = x
    comp["trend"] = res["trend"]
    comp["seasonal"] = res["seasonal"]
    comp["resid"] = res["remainder"]
    comp["seasonally_adjusted"] = comp["trend"] + comp["resid"]
    comp["fitted"] = comp["trend"] + comp["seasonal"]
    comp["resid_valid"] = x.notna() & comp["trend"].notna()       # False = interpolated or outside the fit
    comp["is_interpolated"] = x.isna() & comp["trend"].notna()
    return comp, n_gaps


def decompose(feat, run="main_full", settings=None):
    """The one call modules use: components of a run, from the feature table."""
    return components(run_series(feat, run), settings)