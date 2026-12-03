#!/usr/bin/env python3
"""Module 04 - seasonality analysis with robust STL (period 12).

Reads features/feature_base.csv (stage 02) of a run, decomposes it with stl_core.py
and writes:

  features/seasonality_analysis.csv         per year and run: seasonal amplitude,
                                            peak / trough month, summer-winter contrast
  features/seasonality_indices.csv          per month of year and run: seasonal index
  features/seasonality_components.csv       trend / seasonal / residual of every run
                                            (for inspection: no other module reads it)
  features/seasonality_baseline_check.csv   holdout-year forecasts
  figures/seasonality_analysis_*.png        STL panels, index bars, year overlays
  metrics/seasonality_analysis.json         seasonal strength (computed here), rolling
                                            windows, STL-setting sensitivity, baseline
                                            check, and the settings actually used

Runs: main_full, main_masked, sensitivity_full, sensitivity_masked (see stl_core.py).

The STL code is in stl_core.py, which marks what comes from the M2 detector
(STL_decompostition.py). The plot adapted from that script is marked here with
>>> ADAPTED FROM STL_decompostition.py.

SETTINGS: this module's private settings are the DEFAULTS dictionary below. Shared
settings are read from config.yaml when present (covid.run_modes,
quality.sensitivity_run.enabled, split.test_start / test_end); otherwise the
defaults apply. An optional `seasonality:` block in config.yaml overrides anything.

Usage (from the Behavior folder, virtual environment active):
    python models/criterion_modules/seasonality_analysis.py                  # newest run folder
    python models/criterion_modules/seasonality_analysis.py --run-id behavior_20261130T152411Z
Imports ingest_validate.py, feature_base.py and stl_core.py from the models folder
(one level up), which is put on Python's search path just below.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

_MODELS = str(Path(__file__).resolve().parents[1])      # the models folder
if _MODELS not in sys.path:
    sys.path.insert(0, _MODELS)

from feature_base import find_run, read_manifest  # noqa: E402
from ingest_validate import StageFailure, json_default, load_config, now_utc, resolve, ym  # noqa: E402
from stl_core import (decompose, fit_stl, read_features, run_names,  # noqa: E402
                      settings_fingerprint, stl_settings, strength)

STAGE = "04_seasonality_analysis"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

DEFAULTS = dict(
    primary_run="main_full",            # run used for figures, baseline check, calendar correlations
    run_modes=["full", "masked"],       # config: covid.run_modes
    include_sensitivity_series=True,    # config: quality.sensitivity_run.enabled
    test_start="2017-01",               # config: split.test_start
    test_end="2019-12",                 # config: split.test_end (stops before COVID)
    summer_months=[6, 7, 8, 9],
    winter_months=[12, 1, 2],
    rolling_strength_window=60,         # months
    rolling_strength_step=6,            # months between windows
    rolling_strength_min_obs=36,        # observed months needed inside a window
    overlay_min_observed_months=10,     # a year needs this many months for the overlay plot
    stl_sensitivity={"outer_iter": [1, 15], "seasonal": [13, 25]},   # one-at-a-time refits
)


def module_settings(cfg):
    """DEFAULTS < shared config values (if present) < optional `seasonality:` block."""
    S = dict(DEFAULTS)
    if (cfg.get("covid") or {}).get("run_modes"):
        S["run_modes"] = cfg["covid"]["run_modes"]
    sens = (cfg.get("quality") or {}).get("sensitivity_run") or {}
    if "enabled" in sens:
        S["include_sensitivity_series"] = bool(sens["enabled"])
    split = cfg.get("split") or {}
    for key in ("test_start", "test_end"):
        if split.get(key):
            S[key] = split[key]
    S.update(cfg.get("seasonality") or {})
    return S


# =============================================================================
# Features
# =============================================================================
def run_metrics(comp, n_gaps):
    obs = comp[comp["resid_valid"]]
    return dict(
        n_months=int(len(comp)), n_observed=int(obs.shape[0]), n_interpolated_for_fit=n_gaps,
        n_outside_fit_span=int(comp["trend"].isna().sum()),
        seasonal_strength=round(strength(obs["resid"], obs["seasonal"]), 4),
        trend_strength=round(strength(obs["resid"], obs["trend"]), 4),
        resid_mad=float((obs["resid"] - obs["resid"].median()).abs().median()),
        resid_sd=float(obs["resid"].std()))


def seasonal_indices(comp):
    d = comp.dropna(subset=["trend", "seasonal"]).copy()
    d["pct"] = 100 * d["seasonal"] / d["trend"]
    g = d.groupby(d.index.month)
    months = g.size().index
    return pd.DataFrame({
        "month_of_year": months, "month_name": [MONTHS[m - 1] for m in months],
        "seasonal_mean_gwh_day": g["seasonal"].mean().to_numpy(),
        "seasonal_pct_of_trend": g["pct"].mean().to_numpy(),
        "seasonal_pct_sd_across_years": g["pct"].std().to_numpy(),
        "n_years": g["pct"].count().to_numpy()})


def annual_features(comp, flags, S, run):
    summer, winter = S["summer_months"], S["winter_months"]
    rows = []
    for year, d in comp.groupby(comp.index.year):
        if len(d) < 12 or d["seasonal"].isna().any():
            continue                                    # complete years only
        f = flags.loc[d.index]
        mean_trend = d["trend"].mean()
        s_sum = d.loc[d.index.month.isin(summer), "seasonal"].mean()
        s_win = d.loc[d.index.month.isin(winter), "seasonal"].mean()
        o_sum = d.loc[d.index.month.isin(summer), "observed_per_day"].mean()
        o_win = d.loc[d.index.month.isin(winter), "observed_per_day"].mean()
        amp = d["seasonal"].max() - d["seasonal"].min()
        rows.append(dict(
            run=run, year=int(year), mean_trend_gwh_day=mean_trend,
            amplitude_gwh_day=amp, amplitude_pct_of_trend=100 * amp / mean_trend,
            peak_month=int(d["seasonal"].idxmax().month), trough_month=int(d["seasonal"].idxmin().month),
            summer_winter_contrast_gwh_day=s_sum - s_win,
            summer_winter_contrast_pct_of_trend=100 * (s_sum - s_win) / mean_trend,
            summer_winter_ratio_observed=o_sum / o_win if pd.notna(o_sum) and pd.notna(o_win) else np.nan,
            n_observed_months=int(d["resid_valid"].sum()),
            n_masked_by_policy=int(f["is_masked"].sum()),
            n_interpolated_in_run=int(d["is_interpolated"].sum()),
            n_covid_months=int(f["in_covid_window"].sum())))
    return pd.DataFrame(rows)


def rolling_strength(comp, window, step, min_obs):
    """Seasonal strength inside rolling windows of ONE full fit (uncertainty, not a refit)."""
    out = []
    for i in range(window - 1, len(comp), step):
        w = comp.iloc[i - window + 1:i + 1]
        w = w[w["resid_valid"]]
        if len(w) >= min_obs:
            out.append(dict(window_end=ym([comp.index[i]])[0], n_observed=int(len(w)),
                            seasonal_strength=round(strength(w["resid"], w["seasonal"]), 4)))
    return out


def setting_sensitivity(feat, primary, S, base_comp, base_idx):
    """Refit with other STL settings (DEFAULTS stl_sensitivity); compare with the baseline."""
    out, base = [], stl_settings()
    for param, values in S["stl_sensitivity"].items():
        for value in values:
            if value == base.get(param):
                continue
            comp, _ = decompose(feat, primary, stl_settings(**{param: value}))
            obs = comp[comp["resid_valid"]]
            diff = (seasonal_indices(comp)["seasonal_pct_of_trend"].to_numpy()
                    - base_idx["seasonal_pct_of_trend"].to_numpy())
            out.append(dict(
                setting=f"{param}={value}",
                seasonal_strength=round(strength(obs["resid"], obs["seasonal"]), 4),
                max_abs_index_diff_pct_points=round(float(np.abs(diff).max()), 3),
                seasonal_corr_with_baseline=round(float(comp["seasonal"].corr(base_comp["seasonal"])), 4)))
    return out


def baseline_check(x, S, settings, warnings):
    """Holdout years: STL refit on each training fold vs seasonal naive vs flat last value.

    For every test year Y the training data end in December Y-1 and the whole year
    is forecast from that origin:
      stl_forecast     last trend + drift (last 12 months of trend) + seasonal of that month
      seasonal_naive   actual value 12 months earlier
      last_value_flat  last training value (the non-seasonal baseline)
    Months with a masked actual or masked seasonal-naive reference are not scored.
    """
    start, end = pd.Timestamp(S["test_start"]), pd.Timestamp(S["test_end"])
    rows = []
    for year in range(start.year, end.year + 1):
        train = x.loc[:pd.Timestamp(year - 1, 12, 1)]
        try:
            res, _ = fit_stl(train, settings)           # refit on the training fold only
        except ValueError as exc:
            warnings.append(f"baseline check {year}: {exc}")
            continue
        last = res.index[-1]
        slope = (res["trend"].iloc[-1] - res["trend"].iloc[-13]) / 12 if len(res) >= 13 else 0.0
        flat = train.dropna().iloc[-1]
        for t in pd.date_range(f"{year}-01-01", f"{year}-12-01", freq="MS"):
            if not start <= t <= end:
                continue
            h = (t.year - last.year) * 12 + t.month - last.month
            seas = res["seasonal"][res.index.month == t.month].iloc[-1]
            rows.append(dict(
                month=t.strftime("%Y-%m-%d"), test_year=year, horizon_months=h,
                actual=x.get(t, np.nan),
                stl_forecast=res["trend"].iloc[-1] + h * slope + seas,
                seasonal_naive=x.get(t - pd.DateOffset(years=1), np.nan), last_value_flat=flat))
    df = pd.DataFrame(rows)
    if df.empty:
        warnings.append("baseline check: no testable year")
        return df, {}
    df["scored"] = df[["actual", "seasonal_naive"]].notna().all(axis=1)
    sc = df[df["scored"]]
    summary = {}
    for model in ("stl_forecast", "seasonal_naive", "last_value_flat"):
        err = (sc[model] - sc["actual"]).abs()
        summary[model] = dict(mae_gwh_day=round(float(err.mean()), 3),
                              mape_pct=round(float((100 * err / sc["actual"]).mean()), 2))
    flat_mae = summary["last_value_flat"]["mae_gwh_day"]
    for model in ("stl_forecast", "seasonal_naive", "last_value_flat"):
        summary[model]["skill_vs_flat"] = round(1 - summary[model]["mae_gwh_day"] / flat_mae, 3)
    summary["n_scored_months"] = int(len(sc))
    summary["scored_by_year"] = {int(k): int(v) for k, v in sc.groupby("test_year").size().items()}
    summary["seasonal_pattern_supported"] = bool(
        summary["seasonal_naive"]["mae_gwh_day"] < summary["last_value_flat"]["mae_gwh_day"])
    summary["stl_beats_seasonal_naive"] = bool(
        summary["stl_forecast"]["mae_gwh_day"] < summary["seasonal_naive"]["mae_gwh_day"])
    return df, summary


# =============================================================================
# Figures (report: STL panels, month seasonal index bars, normalized year overlays)
# =============================================================================
def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


# >>> ADAPTED FROM STL_decompostition.py : plot()
# Kept: the 4-panel layout (observed / trend / seasonal / remainder), Agg backend,
# dpi 150, tight_layout, saving then closing the figure.
# Changed: no alert markers (this is module 04, not the detector); masked months and
# the COVID window are shaded instead; title and units (GWh/day) are generic.
def plot_stl_panels(comp, flags, path, title):
    plt = _plt()
    fig, axes = plt.subplots(4, 1, figsize=(9, 8), sharex=True)
    labels = {"observed_per_day": "observed (GWh/day)", "trend": "trend",
              "seasonal": "seasonal", "resid": "remainder"}
    for ax, col in zip(axes, labels):
        data = comp[col] if col != "resid" else comp["resid"].where(comp["resid_valid"])
        ax.plot(comp.index, data, lw=1)
        ax.set_ylabel(labels[col])
        for month in comp.index[flags["in_covid_window"]]:
            ax.axvspan(month, month + pd.DateOffset(months=1), color="grey", alpha=0.15, lw=0)
    for month in comp.index[comp["is_interpolated"]]:
        for ax in axes:
            ax.axvspan(month, month + pd.DateOffset(months=1), color="red", alpha=0.2, lw=0)
    axes[0].text(0.01, 0.95, "grey = COVID window, red = masked month (interpolated for the fit)",
                 transform=axes[0].transAxes, va="top", fontsize=8)
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_indices(indices, primary, path):
    plt = _plt()
    fig, ax = plt.subplots(figsize=(9, 4.5))
    base = indices[indices["run"] == primary].set_index("month_of_year")
    ax.bar(base.index, base["seasonal_pct_of_trend"], yerr=base["seasonal_pct_sd_across_years"],
           color="tab:blue", alpha=0.7, capsize=3, label=f"{primary} (bar, +/- 1 sd across years)")
    for k, (run, d) in enumerate(r for r in indices.groupby("run") if r[0] != primary):
        d = d.set_index("month_of_year")
        ax.plot(d.index + (k - 1) * 0.12, d["seasonal_pct_of_trend"], "o", ms=4, label=run)
    ax.axhline(0, color="k", lw=0.8)
    ax.set_xticks(range(1, 13), MONTHS)
    ax.set_ylabel("seasonal component, % of trend")
    ax.set_title("Monthly seasonal indices (per-day consumption)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_overlays(x, flags, min_obs, path):
    plt = _plt()
    norm = x / x.groupby(x.index.year).transform("mean")
    count = x.groupby(x.index.year).count()
    years = [y for y in sorted(set(x.index.year)) if count.get(y, 0) >= min_obs]
    cmap = plt.get_cmap("viridis")
    fig, ax = plt.subplots(figsize=(10, 4.8))
    covid_years = set(flags.index[flags["in_covid_window"]].year)
    for i, year in enumerate(years):
        d = norm[norm.index.year == year]
        ax.plot(d.index.month, d.to_numpy(), color=cmap(i / max(1, len(years) - 1)), lw=1.2,
                ls="--" if year in covid_years else "-", label=str(year))
    ax.set_xticks(range(1, 13), MONTHS)
    ax.set_ylabel("per-day value / year mean")
    ax.set_title(f"Normalized year overlays: {len(years)} years with >= {min_obs} observed months\n"
                 "(year mean of the available months; dashed = touches COVID window)", fontsize=10)
    ax.legend(ncol=1, fontsize=7, loc="center left", bbox_to_anchor=(1.01, 0.5))
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# =============================================================================
# Main
# =============================================================================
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
        settings = stl_settings(min_months=cfg.get("audit", {}).get("min_months", 36))
        fingerprint = settings_fingerprint(settings)
        runs = run_names(S["run_modes"], S["include_sensitivity_series"])
        primary = S["primary_run"]
        if primary not in runs:
            raise StageFailure(f"primary_run '{primary}' is not one of {runs}")
        flags = feat[["is_masked", "is_flagged", "in_covid_window"]]

        comps, metrics, annual, indices = {}, {}, [], []
        for name in runs:
            comp, n_gaps = decompose(feat, name, settings)
            comps[name] = comp
            metrics[name] = run_metrics(comp, n_gaps)
            annual.append(annual_features(comp, flags, S, name))
            idx = seasonal_indices(comp)
            idx.insert(0, "run", name)
            indices.append(idx)
            r = rolling_strength(comp, S["rolling_strength_window"], S["rolling_strength_step"],
                                 S["rolling_strength_min_obs"])
            vals = [w["seasonal_strength"] for w in r]
            metrics[name]["rolling_strength"] = dict(
                window_months=S["rolling_strength_window"], n_windows=len(vals),
                min=min(vals, default=None), median=float(np.median(vals)) if vals else None,
                max=max(vals, default=None), windows=r)
            if n_gaps:
                rep["warnings"].append(f"{name}: {n_gaps} month(s) interpolated to let STL run")
            if metrics[name]["n_outside_fit_span"]:
                rep["warnings"].append(f"{name}: {metrics[name]['n_outside_fit_span']} masked "
                                       "month(s) at the start or end are outside the fit")
        annual = pd.concat(annual, ignore_index=True)
        indices = pd.concat(indices, ignore_index=True)

        primary_comp = comps[primary]
        base_idx = indices[indices["run"] == primary].reset_index(drop=True)
        sensitivity = setting_sensitivity(feat, primary, S, primary_comp, base_idx)
        x_primary = primary_comp["observed_per_day"]
        check_df, check_summary = baseline_check(x_primary, S, settings, rep["warnings"])

        calendar_corr = {}
        for col in ("ramadan_share", "working_days", "eid_days"):
            if col in feat.columns:
                calendar_corr[col] = round(float(
                    primary_comp["resid"].where(primary_comp["resid_valid"]).corr(feat[col])), 3)

        # ---- write ----
        feats, figs, mets = run_dir / "features", run_dir / "figures", run_dir / "metrics"
        for d in (feats, figs, mets):
            d.mkdir(parents=True, exist_ok=True)
        long = pd.concat([c.assign(run=n) for n, c in comps.items()])
        parts = long["run"].str.split("_", n=1, expand=True)
        long["series"], long["covid_mode"] = parts[0], parts[1]
        long = long.join(flags)
        long["is_primary"] = long["run"] == primary
        long["stl_settings_id"] = fingerprint
        out = long.reset_index()
        out["month"] = out["month"].dt.strftime("%Y-%m-%d")
        lead = ["month", "run", "series", "covid_mode", "is_primary"]
        out[lead + [c for c in out.columns if c not in lead]].to_csv(feats / "seasonality_components.csv", index=False)
        annual.to_csv(feats / "seasonality_analysis.csv", index=False)
        indices.to_csv(feats / "seasonality_indices.csv", index=False)
        check_df.to_csv(feats / "seasonality_baseline_check.csv", index=False)
        plot_stl_panels(primary_comp, flags, figs / "seasonality_analysis_stl_panels.png",
                        f"Robust STL - per-day consumption (GWh/day), run: {primary}")
        plot_indices(indices, primary, figs / "seasonality_analysis_seasonal_indices.png")
        plot_overlays(x_primary, flags, S["overlay_min_observed_months"],
                      figs / "seasonality_analysis_year_overlays.png")

        outputs = [str(feats / n) for n in ("seasonality_analysis.csv", "seasonality_indices.csv",
                                            "seasonality_components.csv", "seasonality_baseline_check.csv")] + \
                  [str(p) for p in sorted(figs.glob("seasonality_analysis_*.png"))]
        rep.update(
            status="SUCCEEDED", primary_run=primary, runs=metrics,
            settings_used=dict(module=S, stl=settings, stl_settings_id=fingerprint),
            stl_setting_sensitivity=sensitivity, baseline_check=check_summary,
            residual_calendar_correlation=dict(
                values=calendar_corr,
                note="STL is univariate: Ramadan and working-day effects stay in the residual. "
                     "A clearly non-zero correlation means they remain there."),
            seasonal_strength_formula="max(0, 1 - Var(residual) / Var(seasonal + residual)), observed months only",
            outputs=outputs)
    except StageFailure as exc:
        if str(exc):
            rep["errors"].append(str(exc))
    except (KeyError, ValueError) as exc:
        rep["errors"].append(f"{type(exc).__name__}: {exc}")

    rep["started_at"], rep["finished_at"] = started, now_utc()
    if run_dir is None:
        print_summary(rep)
        return 1
    (run_dir / "metrics").mkdir(exist_ok=True)
    metrics_path = run_dir / "metrics" / "seasonality_analysis.json"
    metrics_path.write_text(json.dumps(rep, indent=2, default=json_default), encoding="utf-8")
    if manifest is not None:
        manifest.setdefault("stages", {})[STAGE] = dict(
            status=rep["status"], started_at=started, finished_at=rep["finished_at"],
            warnings=rep["warnings"], errors=rep["errors"], primary_run=rep.get("primary_run"),
            stl_settings_id=rep.get("settings_used", {}).get("stl_settings_id"),
            outputs=rep.get("outputs", []) + [str(metrics_path)])
        manifest_path.write_text(json.dumps(manifest, indent=2, default=json_default), encoding="utf-8")
    print_summary(rep)
    return 0 if rep["status"] != "FAILED" else 1


def print_summary(rep):
    line = "=" * 70
    print(f"\n{line}\nMODULE 04 - {rep['status']}\n{line}")
    if rep.get("runs"):
        print(f"Run folder: {rep['run_id']} | primary run: {rep['primary_run']} | "
              f"STL settings id: {rep['settings_used']['stl_settings_id']}")
        print(f"{'run':20s} {'seasonal strength':>18s} {'trend strength':>15s} {'observed':>9s}")
        for name, m in rep["runs"].items():
            print(f"{name:20s} {m['seasonal_strength']:18.3f} {m['trend_strength']:15.3f} {m['n_observed']:9d}")
        for s in rep["stl_setting_sensitivity"]:
            print(f"  setting {s['setting']:14s} strength {s['seasonal_strength']:.3f}, "
                  f"max index change {s['max_abs_index_diff_pct_points']} pct points")
        bc = rep["baseline_check"]
        if bc:
            print("Holdout check (MAE, GWh/day): " + ", ".join(
                f"{k}={bc[k]['mae_gwh_day']}" for k in ("stl_forecast", "seasonal_naive", "last_value_flat"))
                + f" | seasonal pattern supported: {bc['seasonal_pattern_supported']}")
        print(f"Residual vs calendar (correlation): {rep['residual_calendar_correlation']['values']}")
    for kind in ("errors", "warnings"):
        if rep[kind]:
            print(f"\n{kind.upper()}:")
            for item in rep[kind]:
                print(f"  - {item}")
    if rep.get("outputs"):
        print("\nOutputs:")
        for p in rep["outputs"]:
            print(f"  {p}")


def main():
    models = Path(__file__).resolve().parents[1]
    ap = argparse.ArgumentParser(description="Module 04: seasonality analysis (robust STL)")
    ap.add_argument("--config", default=str(models / "config.yaml"))
    ap.add_argument("--run-id", default=None, help="default: the newest run folder")
    args = ap.parse_args()
    sys.exit(run(args.config, args.run_id))


if __name__ == "__main__":
    main()