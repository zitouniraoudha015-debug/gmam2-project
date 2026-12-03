#!/usr/bin/env python3
"""Module 06 - consumption volatility analysis using shared robust STL.

Reads feature_base.csv, calls stl_core.decompose for the configured run variants,
and writes monthly volatility features, a CSV run summary, a CSV of segment-level
ARCH-LM results, figures and JSON metrics. Masked/interpolated STL residuals are
never scored, and ARCH-LM never bridges missing-month gaps.

Usage:
  python models/criterion_modules/volatility_analysis.py
  python models/criterion_modules/volatility_analysis.py --run-id RUN_ID
  python models/criterion_modules/volatility_analysis.py --self-test
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

_MODELS = str(Path(__file__).resolve().parents[1])
if _MODELS not in sys.path:
    sys.path.insert(0, _MODELS)

from feature_base import find_run, read_manifest  # noqa: E402
from ingest_validate import StageFailure, json_default, load_config, now_utc, resolve  # noqa: E402
from stl_core import decompose, read_features, run_names, settings_fingerprint, stl_settings  # noqa: E402

STAGE = "06_volatility_analysis"
DEFAULTS = dict(
    primary_run="main_full",
    run_modes=["full", "masked"],
    include_sensitivity_series=True,
    rolling_window=12,
    rolling_min_obs=9,
    quantile_low=0.10,
    quantile_high=0.90,
    arch_min_obs=60,
    arch_lags=12,
    arch_enabled=True,
)


def module_settings(cfg):
    s = dict(DEFAULTS)
    if (cfg.get("covid") or {}).get("run_modes"):
        s["run_modes"] = cfg["covid"]["run_modes"]
    sens = (cfg.get("quality") or {}).get("sensitivity_run") or {}
    if "enabled" in sens:
        s["include_sensitivity_series"] = bool(sens["enabled"])
    s.update(cfg.get("volatility") or {})
    return s


def rolling_features(comp, window, min_obs, q_low, q_high):
    """Rolling level and STL-residual dispersion; calendar positions are preserved."""
    out = pd.DataFrame(index=comp.index)
    suffix = f"{int(window)}m"
    level = comp["observed_per_day"].where(comp["resid_valid"])
    resid = comp["resid"].where(comp["resid_valid"])
    level_sd = level.rolling(window, min_periods=min_obs).std()
    mean = level.rolling(window, min_periods=min_obs).mean()
    resid_sd = resid.rolling(window, min_periods=min_obs).std()
    out[f"rolling_level_sd_{suffix}"] = level_sd
    out[f"rolling_level_cv_{suffix}"] = level_sd / mean.where(mean > 0)
    out[f"rolling_resid_sd_{suffix}"] = resid_sd
    out[f"rolling_resid_mad_{suffix}"] = resid.rolling(window, min_periods=min_obs).apply(
        lambda x: float(np.median(np.abs(x - np.median(x)))), raw=True)
    out[f"rolling_resid_quantile_spread_{suffix}"] = resid.rolling(
        window, min_periods=min_obs).quantile(q_high) - resid.rolling(
        window, min_periods=min_obs).quantile(q_low)
    trend = comp["trend"].where(comp["resid_valid"])
    out[f"rolling_resid_sd_pct_trend_{suffix}"] = 100 * resid_sd / trend.where(trend > 0)
    center = float(resid.median()) if resid.notna().any() else np.nan
    mad = float((resid - center).abs().median()) if resid.notna().any() else np.nan
    scale = 1.4826 * mad
    out["resid_abs_robust_z"] = (np.abs(resid - center) / scale
                                 if np.isfinite(scale) and scale > 0
                                 else np.nan)
    return out


def contiguous_observed_segments(series):
    """Split a monthly series into finite runs; never bridge a missing month."""
    values = pd.Series(series, dtype=float)
    finite_positions = np.flatnonzero(np.isfinite(values.to_numpy(dtype=float)))
    if not len(finite_positions):
        return []

    # A segment continues only when both rows are observed AND their timestamps
    # are adjacent calendar months. This also protects against irregular indexes.
    groups, current = [], [int(finite_positions[0])]
    for position in finite_positions[1:]:
        previous = current[-1]
        adjacent = position == previous + 1
        if adjacent and isinstance(values.index, pd.DatetimeIndex):
            adjacent = (values.index[position].to_period("M").ordinal
                        - values.index[previous].to_period("M").ordinal) == 1
        if adjacent:
            current.append(int(position))
        else:
            groups.append(np.asarray(current, dtype=int))
            current = [int(position)]
    groups.append(np.asarray(current, dtype=int))

    segments = []
    for number, positions in enumerate(groups, start=1):
        part = values.iloc[positions]
        segments.append({
            "segment_id": int(number),
            "start_month": pd.Timestamp(part.index[0]).strftime("%Y-%m"),
            "end_month": pd.Timestamp(part.index[-1]).strftime("%Y-%m"),
            "n": int(len(part)),
            "values": part.to_numpy(dtype=float),
        })
    return segments


def arch_diagnostic(resid, min_obs, lags, enabled):
    """Run ARCH-LM separately on each contiguous observed residual segment.

    Missing months are time breaks: observations on opposite sides of a gap
    are never placed next to one another in the ARCH regression. Segment p-values
    are returned separately; no artificial pooled test or pooled p-value is made.
    """
    if not enabled:
        return {"status": "DISABLED", "n_observed": int(pd.Series(resid).notna().sum()),
                "n_segments": 0, "n_tested_segments": 0, "segments": []}
    if int(lags) < 1:
        raise ValueError("ARCH-LM lags must be at least 1")

    from statsmodels.stats.diagnostic import het_arch

    segments = contiguous_observed_segments(resid)
    required = int(max(min_obs, 2 * int(lags) + 5))
    results = []
    tested = 0
    for segment in segments:
        row = {k: segment[k] for k in ("segment_id", "start_month", "end_month", "n")}
        if segment["n"] < required:
            row.update(status="INSUFFICIENT_DATA", required_observations=required)
        else:
            try:
                lm, lm_p, f_stat, f_p = het_arch(segment["values"], nlags=int(lags), ddof=0)
                row.update(
                    status="OK", lags=int(lags),
                    lm_statistic=float(lm), lm_pvalue=float(lm_p),
                    f_statistic=float(f_stat), f_pvalue=float(f_p),
                )
                tested += 1
            except Exception as exc:
                row.update(status="ERROR", lags=int(lags), message=str(exc))
        results.append(row)

    # Correct for testing multiple segments within the same run. The raw p-values
    # remain available; Holm-adjusted values are provided for cautious inference.
    tested_rows = [row for row in results if row.get("status") == "OK"]
    if tested_rows:
        from statsmodels.stats.multitest import multipletests
        for raw_key, adjusted_key in (("lm_pvalue", "lm_pvalue_holm"),
                                      ("f_pvalue", "f_pvalue_holm")):
            raw_p = [row[raw_key] for row in tested_rows]
            adjusted = multipletests(raw_p, method="holm")[1]
            for row, value in zip(tested_rows, adjusted):
                row[adjusted_key] = float(value)

    error_count = sum(row.get("status") == "ERROR" for row in results)
    if not segments:
        status = "NO_OBSERVED_SEGMENTS"
    elif tested == 0 and error_count:
        status = "ERROR"
    elif tested == 0:
        status = "INSUFFICIENT_DATA"
    else:
        status = "OK" if len(segments) == 1 and error_count == 0 else "SEGMENTED_TESTS"
    return {
        "status": status,
        "n_observed": int(sum(s["n"] for s in segments)),
        "n_segments": int(len(segments)),
        "n_tested_segments": int(tested),
        "minimum_segment_observations": required,
        "lags": int(lags),
        "p_values_are_segment_specific": True,
        "multiple_testing_correction": "Holm within this run across its tested contiguous segments",
        "segments": results,
    }


def summary_csv_row(run_name, summary):
    """Flatten run-level statistics for the CSV feature store."""
    row = {"run": run_name}
    row.update({k: v for k, v in summary.items() if k != "arch_lm"})
    arch = summary.get("arch_lm", {})
    row.update(
        arch_lm_status=arch.get("status"),
        arch_lm_n_observed=arch.get("n_observed"),
        arch_lm_n_segments=arch.get("n_segments"),
        arch_lm_n_tested_segments=arch.get("n_tested_segments"),
        arch_lm_lags=arch.get("lags"),
    )
    return row


def arch_segments_rows(run_name, arch_result):
    """Long-form, one row per contiguous residual segment (including short ones)."""
    rows = []
    for segment in arch_result.get("segments", []):
        rows.append({"run": run_name, **segment})
    return rows


def summarize(comp, roll, S):
    obs = comp.loc[comp["resid_valid"]]
    r = obs["resid"].dropna()
    med = float(r.median()) if len(r) else np.nan
    mad = float(np.median(np.abs(r - med))) if len(r) else np.nan
    qlo, qhi = r.quantile([S["quantile_low"], S["quantile_high"]]) if len(r) else (np.nan, np.nan)
    level = obs["observed_per_day"].dropna()
    level_mean = float(level.mean()) if len(level) else np.nan
    level_sd = float(level.std()) if len(level) > 1 else np.nan
    return {
        "n_months": int(len(comp)), "n_observed": int(len(obs)),
        "n_interpolated_for_fit": int(comp["is_interpolated"].sum()),
        "n_outside_fit_span": int(comp["trend"].isna().sum()),
        "level_mean_gwh_day": level_mean, "level_sd_gwh_day": level_sd,
        "level_cv": level_sd / level_mean if level_mean > 0 else None,
        "resid_sd_gwh_day": float(r.std()) if len(r) > 1 else None,
        "resid_mad_gwh_day": mad,
        "resid_robust_sd_gwh_day": 1.4826 * mad if np.isfinite(mad) else None,
        "resid_quantile_spread_gwh_day": float(qhi - qlo) if np.isfinite(qlo) else None,
        f"median_rolling_resid_sd_{int(S['rolling_window'])}m": float(
            roll[f"rolling_resid_sd_{int(S['rolling_window'])}m"].median())
            if roll[f"rolling_resid_sd_{int(S['rolling_window'])}m"].notna().any() else None,
        f"median_rolling_level_cv_{int(S['rolling_window'])}m": float(
            roll[f"rolling_level_cv_{int(S['rolling_window'])}m"].median())
            if roll[f"rolling_level_cv_{int(S['rolling_window'])}m"].notna().any() else None,
    }


def _plot(comp, all_roll, primary, figs):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    c = comp[primary]
    r = all_roll[primary]
    fig, ax = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
    ax[0].plot(c.index, c["resid"].where(c["resid_valid"]), lw=0.9)
    ax[0].axhline(0, color="black", lw=0.7)
    ax[0].set_ylabel("STL residual (GWh/day)")
    ax[0].set_title(f"Observed-month STL residuals — {primary}")
    window = next((c for c in r.columns if c.startswith("rolling_resid_sd_") and c.endswith("m")),
                  "rolling_resid_sd_12m")
    suffix = window.removeprefix("rolling_resid_sd_")
    mad_col = f"rolling_resid_mad_{suffix}"
    ax[1].plot(r.index, r[window], label="Residual rolling SD")
    ax[1].plot(r.index, r[mad_col] * 1.4826, label="Robust SD (1.4826 × MAD)")
    ax[1].set_ylabel("GWh/day"); ax[1].legend()
    fig.tight_layout(); fig.savefig(figs / "volatility_analysis_residual_sd.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 4.5))
    cv_col = next((c for c in r.columns if c.startswith("rolling_level_cv_") and c.endswith("m")),
                  "rolling_level_cv_12m")
    ax.plot(r.index, r[cv_col] * 100, label="Level CV")
    ax.set_ylabel("CV (%)"); ax.set_title(f"{cv_col.removeprefix('rolling_level_cv_')} rolling consumption CV — {primary}")
    ax.legend(); fig.tight_layout()
    fig.savefig(figs / "volatility_analysis_level_cv.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(11, 4.5))
    z = r["resid_abs_robust_z"].where(c["resid_valid"])
    ax.plot(z.index, z, lw=0.9)
    ax.axhline(3.5, color="tab:red", ls="--", lw=0.9, label="3.5 robust-z reference")
    ax.set_ylabel("Absolute robust residual z-score")
    ax.set_title(f"Absolute robust residual deviations — {primary}")
    ax.legend(); fig.tight_layout()
    fig.savefig(figs / "volatility_analysis_robust_deviations.png", dpi=150); plt.close(fig)


def run(config_path, run_id=None):
    started = now_utc()
    rep = {"stage": STAGE, "status": "FAILED", "errors": [], "warnings": []}
    run_dir = manifest = manifest_path = None
    try:
        cfg, root, _ = load_config(config_path)
        run_dir = find_run(resolve(root, cfg["run"]["output_root"]), run_id)
        manifest_path, manifest = read_manifest(run_dir, cfg)
        if manifest.get("stages", {}).get("02_feature_base", {}).get("status") != "SUCCEEDED":
            raise StageFailure("Stage 02 has not succeeded for this run: run feature_base.py first")
        rep["run_id"] = run_dir.name
        feat = read_features(run_dir / "features" / "feature_base.csv")
        S = module_settings(cfg)
        if S["rolling_window"] < 2 or not 1 <= S["rolling_min_obs"] <= S["rolling_window"]:
            raise StageFailure("Invalid rolling_window / rolling_min_obs configuration")
        if int(S["arch_lags"]) < 1 or int(S["arch_min_obs"]) < 3:
            raise StageFailure("arch_lags must be >= 1 and arch_min_obs must be >= 3")
        if not 0 < S["quantile_low"] < S["quantile_high"] < 1:
            raise StageFailure("Require 0 < quantile_low < quantile_high < 1")
        settings = stl_settings(min_months=cfg.get("audit", {}).get("min_months", 36))
        fingerprint = settings_fingerprint(settings)
        runs = run_names(S["run_modes"], S["include_sensitivity_series"])
        primary = S["primary_run"]
        if primary not in runs:
            raise StageFailure(f"primary_run '{primary}' is not one of {runs}")

        comps, rolls, summaries = {}, {}, {}
        arch_rows = []
        for name in runs:
            comp, n_gaps = decompose(feat, name, settings)
            roll = rolling_features(comp, S["rolling_window"], S["rolling_min_obs"],
                                    S["quantile_low"], S["quantile_high"])
            comps[name], rolls[name] = comp, roll
            summaries[name] = summarize(comp, roll, S)
            summaries[name]["arch_lm"] = arch_diagnostic(
                comp["resid"].where(comp["resid_valid"]), S["arch_min_obs"],
                S["arch_lags"], S["arch_enabled"])
            arch_rows.extend(arch_segments_rows(name, summaries[name]["arch_lm"]))
            summaries[name]["n_interpolated_for_fit"] = int(n_gaps)
            if summaries[name]["arch_lm"]["status"] == "SEGMENTED_TESTS":
                arch_info = summaries[name]["arch_lm"]
                rep["warnings"].append(
                    f"{name}: ARCH-LM considered {arch_info['n_segments']} contiguous segments; "
                    f"{arch_info['n_tested_segments']} had enough observations. "
                    "P-values are segment-specific, not pooled")
            elif summaries[name]["arch_lm"]["status"] == "INSUFFICIENT_DATA":
                rep["warnings"].append(
                    f"{name}: no contiguous residual segment met the minimum ARCH-LM sample size "
                    f"({summaries[name]['arch_lm']['minimum_segment_observations']} months)")
            if n_gaps:
                rep["warnings"].append(f"{name}: {n_gaps} missing/masked month(s) interpolated for STL only")
            if summaries[name]["n_outside_fit_span"]:
                rep["warnings"].append(f"{name}: masked month(s) outside STL fit span have no components")

        feats = run_dir / "features"; figs = run_dir / "figures"; mets = run_dir / "metrics"
        for d in (feats, figs, mets): d.mkdir(parents=True, exist_ok=True)
        monthly = []
        for name in runs:
            d = comps[name].join(rolls[name])
            d.insert(0, "run", name)
            d["resid_valid"] = comps[name]["resid_valid"]
            d["stl_settings_id"] = fingerprint
            monthly.append(d.reset_index(names="month"))
        monthly = pd.concat(monthly, ignore_index=True)
        monthly["month"] = pd.to_datetime(monthly["month"]).dt.strftime("%Y-%m-%d")
        monthly.to_csv(feats / "volatility_analysis.csv", index=False)
        summary_df = pd.DataFrame([summary_csv_row(k, v) for k, v in summaries.items()])
        summary_path = feats / "volatility_analysis_summary.csv"
        summary_df.to_csv(summary_path, index=False)
        arch_columns = ["run", "segment_id", "start_month", "end_month", "n", "status",
                        "required_observations", "lags", "lm_statistic", "lm_pvalue",
                        "lm_pvalue_holm", "f_statistic", "f_pvalue", "f_pvalue_holm", "message"]
        arch_path = feats / "volatility_analysis_arch_segments.csv"
        pd.DataFrame(arch_rows, columns=arch_columns).to_csv(arch_path, index=False)
        # Remove the feature-folder JSON produced by the first draft; the durable
        # structured JSON report belongs in metrics/, while feature summaries are CSV.
        legacy_summary = feats / "volatility_analysis_summary.json"
        if legacy_summary.exists():
            legacy_summary.unlink()
        _plot(comps, rolls, primary, figs)
        outputs = [str(feats / "volatility_analysis.csv"), str(summary_path), str(arch_path)] + [
                   str(p) for p in sorted(figs.glob("volatility_analysis_*.png"))]
        rep.update(status="SUCCEEDED", primary_run=primary, runs=summaries,
                   settings_used={"module": S, "stl": settings, "stl_settings_id": fingerprint},
                   methodology={
                       "rolling_window": "calendar-month rolling windows; missing/masked observations remain missing",
                       "level_cv": "rolling SD / rolling mean of positive observed consumption",
                       "residual_mad": "median absolute deviation around the residual median",
                       "arch_lm": "ARCH-LM is estimated independently on each sufficiently long contiguous observed-residual segment; missing months are never bridged. Raw and Holm-adjusted p-values are reported per segment, with no pooled p-value.",
                       "warning": "Full-sample STL residual diagnostics are retrospective, not leakage-safe forecasts."
                   }, outputs=outputs)
    except StageFailure as exc:
        if str(exc): rep["errors"].append(str(exc))
    except Exception as exc:
        rep["errors"].append(f"{type(exc).__name__}: {exc}")
    rep["started_at"], rep["finished_at"] = started, now_utc()
    if run_dir is None:
        print_summary(rep); return 1
    (run_dir / "metrics").mkdir(exist_ok=True)
    metrics_path = run_dir / "metrics" / "volatility_analysis.json"
    metrics_path.write_text(json.dumps(rep, indent=2, default=json_default), encoding="utf-8")
    if manifest is not None:
        manifest.setdefault("stages", {})[STAGE] = {
            "status": rep["status"], "started_at": started, "finished_at": rep["finished_at"],
            "warnings": rep["warnings"], "errors": rep["errors"],
            "stl_settings_id": rep.get("settings_used", {}).get("stl_settings_id"),
            "outputs": rep.get("outputs", []) + [str(metrics_path)]}
        manifest_path.write_text(json.dumps(manifest, indent=2, default=json_default), encoding="utf-8")
    print_summary(rep)
    return 0 if rep["status"] == "SUCCEEDED" else 1


def synthetic_self_test():
    from stl_core import components
    idx = pd.date_range("2008-01-01", periods=180, freq="MS")
    t = np.arange(len(idx))
    y = 100 + 0.25*t + 8*np.sin(2*np.pi*t/12) + (1 + 0.012*t)*np.sin(2*np.pi*t/5)
    x = pd.Series(y, index=idx, name="synthetic")
    x.iloc[40] = np.nan
    comp, gaps = components(x, stl_settings())
    r = rolling_features(comp, 12, 9, 0.1, 0.9)
    assert gaps == 1 and not bool(comp.loc[idx[40], "resid_valid"])
    assert r["rolling_resid_sd_12m"].notna().sum() > 50
    assert summarize(comp, r, DEFAULTS)["n_observed"] == 179

    # Regression test: segments separated by missing months must remain separate.
    gap_idx = pd.date_range("2010-01-01", periods=150, freq="MS")
    rng = np.random.default_rng(123)
    vals = pd.Series(rng.normal(size=150), index=gap_idx, dtype=float)
    vals.iloc[70:75] = np.nan
    segmented = arch_diagnostic(vals, 50, 12, True)
    assert segmented["n_segments"] == 2, segmented
    assert segmented["n_tested_segments"] == 2, segmented
    assert all(seg["start_month"] and seg["end_month"] for seg in segmented["segments"])
    assert all(seg["status"] == "OK" for seg in segmented["segments"])
    assert all("lm_pvalue_holm" in seg and "f_pvalue_holm" in seg
               for seg in segmented["segments"])

    # Even without NaN rows, a non-adjacent monthly index must split segments.
    irregular_idx = gap_idx.delete(slice(70, 75))
    irregular = pd.Series(rng.normal(size=len(irregular_idx)), index=irregular_idx)
    assert len(contiguous_observed_segments(irregular)) == 2

    short = pd.Series([1.0, 2.0, np.nan, 3.0, 4.0],
                      index=pd.date_range("2020-01-01", periods=5, freq="MS"))
    insufficient = arch_diagnostic(short, 30, 12, True)
    assert insufficient["status"] == "INSUFFICIENT_DATA"
    assert insufficient["n_tested_segments"] == 0
    assert arch_diagnostic(vals, 50, 12, False)["status"] == "DISABLED"
    print("Module 06 synthetic self-test: PASS (including no-gap-bridging ARCH-LM test)")
    return 0


def print_summary(rep):
    print(f"\nMODULE 06 - {rep['status']}")
    if rep.get("run_id"): print(f"Run: {rep['run_id']} | primary: {rep.get('primary_run')}")
    for k, v in rep.get("runs", {}).items():
        print(f"  {k:20s} n={v['n_observed']:4d} resid SD={v['resid_sd_gwh_day']}")
    for e in rep.get("errors", []): print("ERROR:", e)
    for w in rep.get("warnings", []): print("WARNING:", w)


def main():
    ap = argparse.ArgumentParser(description="Module 06: consumption volatility analysis")
    ap.add_argument("--config", default=str(Path(__file__).resolve().parents[1] / "config.yaml"))
    ap.add_argument("--run-id", default=None)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    sys.exit(synthetic_self_test() if a.self_test else run(a.config, a.run_id))


if __name__ == "__main__":
    main()
