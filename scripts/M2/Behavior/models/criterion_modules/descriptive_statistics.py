#!/usr/bin/env python3
"""Stage 03 - descriptive statistics of electricity consumption.

Reads   features/feature_base.csv of an existing run (stages 01 and 02 done).
Writes  features/descriptive_statistics.csv          long table of statistics
        features/descriptive_statistics_monthly.csv  time-safe monthly feature
        features/descriptive_statistics_annual.csv   within-year summary per complete year
        figures/descriptive_statistics_distribution.png
        figures/descriptive_statistics_detrended.png
        metrics/descriptive_statistics.json
and adds its entry to run_manifest.json.

Settings for THIS module live in MODULE_CONFIG below. config.yaml is only used
for dataset, COVID window, quality policy and run settings.

Run from the Behavior folder:
    python models/criterion_modules/descriptive_statistics.py [--run-id RUN_ID]
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.ticker import MaxNLocator
from scipy import stats

HERE = Path(__file__).resolve().parent
MODELS = HERE.parent
sys.path.insert(0, str(MODELS))

from ingest_validate import (StageFailure, json_default, load_config, now_utc,  # noqa: E402
                             resolve, ym)
from feature_base import find_run, read_manifest  # noqa: E402

STAGE = "03_descriptive_statistics"
NAME = "descriptive_statistics"

# =============================================================================
# MODULE SETTINGS
# =============================================================================
MODULE_CONFIG = dict(
    variants=["main", "sensitivity", "covid_masked"],
    trim_fraction=0.10,            # each tail cut for the trimmed mean
    percentiles=[10, 90],
    min_n=8,                       # fewer observations: statistics are left empty
    # Validation thresholds (they only create warnings)
    robust_gap_warn_pct=5.0,       # |mean - median| / median
    robust_sd_ratio_warn=1.25,     # sd / (1.4826 * MAD): heavy tails or outliers
    sensitivity_warn_pct=5.0,      # change of a statistic between variants
    trend_variance_warn=0.5,       # share of variance explained by the linear trend
    # Time-safe monthly feature
    min_past_years=3,              # earlier years needed for rel_to_past_same_month_median
    # Covariance with covariates (only if they were joined by stage 02)
    covariance_min_obs=24,         # monthly pairs needed for weather covariance
    partial_if_covariates_missing=True,   # status PARTIAL when weather / GDP are absent
    # Figures
    histogram_bins=15,
    histogram_year_groups=4,       # histogram bars are split into this many equal-length
                                   # year periods (1 = no split); derived from the data
)

VARIANTS = {
    "main": ("value_per_day", False),
    "sensitivity": ("value_per_day_sensitivity", False),
    "covid_masked": ("value_per_day", True),
}
SERIES = ("per_day", "rel_to_trend")   # per_day in GWh/day; rel_to_trend = value / trend - 1
REQUIRED = ["month", "value_per_day", "value_per_day_sensitivity", "in_covid_window",
            "is_masked", "is_flagged", "month_of_year", "year", "days_in_month"]
MONTH_LABELS = list("JFMAMJJASOND")
TEAL, ORANGE = "#2b6a83", "#d9923b"


# ---- loading ----------------------------------------------------------------
def load_features(run_dir):
    path = run_dir / "features" / "feature_base.csv"
    if not path.exists():
        raise StageFailure(f"No feature_base.csv in {run_dir}: run stage 02 first")
    feat = pd.read_csv(path, parse_dates=["month"]).set_index("month")
    missing = [c for c in REQUIRED if c != "month" and c not in feat.columns]
    if missing:
        raise StageFailure(f"feature_base.csv lacks column(s) {missing}")
    full = pd.date_range(feat.index.min(), feat.index.max(), freq="MS", name="month")
    if not feat.index.equals(full):
        raise StageFailure("feature_base.csv is not a regular monthly series")
    for col in ("in_covid_window", "is_masked", "is_flagged"):
        feat[col] = feat[col].astype(bool)
    return feat


def check_previous_stages(manifest):
    stage2 = manifest.get("stages", {}).get("02_feature_base", {})
    if stage2.get("status") != "SUCCEEDED":
        raise StageFailure(f"Stage 02 status is {stage2.get('status')!r}: run stage 02 first")
    if stage2.get("leakage_check") not in (None, "PASSED"):
        raise StageFailure("Stage 02 leakage check did not pass")


def variant_series(feat, name):
    column, mask_covid = VARIANTS[name]
    if column not in feat.columns:
        raise StageFailure(f"Column {column} is needed for variant '{name}'")
    s = feat[column].astype(float).copy()
    if mask_covid:
        s[feat["in_covid_window"]] = np.nan
    return s


# ---- statistics -------------------------------------------------------------
def stat_names(mc):
    return (["n", "mean", "median", "trimmed_mean", "sd", "variance", "cv", "mad",
             "robust_sd"] + [f"p{int(p)}" for p in mc["percentiles"]]
            + ["iqr", "skewness"])


def describe(values, mc, cv_defined=True):
    """All univariate statistics of one group. Empty if fewer than min_n values."""
    x = pd.Series(values, dtype=float).dropna().to_numpy()
    out = {k: np.nan for k in stat_names(mc)}
    out["n"] = len(x)
    if len(x) < mc["min_n"]:
        return out
    mean, med = x.mean(), np.median(x)
    sd = x.std(ddof=1)
    mad = np.median(np.abs(x - med))
    out.update(mean=mean, median=med, sd=sd, variance=sd ** 2, mad=mad,
               robust_sd=1.4826 * mad,
               trimmed_mean=stats.trim_mean(x, mc["trim_fraction"]),
               iqr=np.percentile(x, 75) - np.percentile(x, 25),
               skewness=stats.skew(x, bias=False))
    for p in mc["percentiles"]:
        out[f"p{int(p)}"] = np.percentile(x, p)
    if cv_defined and mean > 0:
        out["cv"] = sd / mean
    return out


def trend_and_relative(series):
    """Theil-Sen linear trend on the valid months; relative deviation value/trend - 1."""
    pos = np.arange(len(series), dtype=float)
    y = series.to_numpy(float)
    ok = ~np.isnan(y)
    nan = pd.Series(np.nan, index=series.index)
    if ok.sum() < 3:
        return nan, nan, np.nan, np.nan
    slope, intercept, _, _ = stats.theilslopes(y[ok], pos[ok])
    trend = intercept + slope * pos
    rel = np.where(trend > 0, y / trend - 1, np.nan)
    resid = y[ok] - trend[ok]
    share = 1 - resid.var(ddof=1) / y[ok].var(ddof=1) if y[ok].var(ddof=1) > 0 else np.nan
    return pd.Series(rel, index=series.index), pd.Series(trend, index=series.index), \
        float(slope), float(share)


def build_variants(feat, mc):
    data = {}
    for name in mc["variants"]:
        if name not in VARIANTS:
            raise StageFailure(f"Unknown variant '{name}' in MODULE_CONFIG")
        s = variant_series(feat, name)
        rel, trend, slope, share = trend_and_relative(s)
        data[name] = dict(per_day=s, rel_to_trend=rel, trend=trend,
                          slope_per_month=slope, trend_variance_share=share)
    return data


def statistics_table(feat, data, mc):
    rows = []
    month = feat["month_of_year"]
    for variant, d in data.items():
        for series in SERIES:
            values, cv_ok = d[series], series == "per_day"
            groups = [("all", "all", values)] + \
                     [("month_of_year", m, values[month == m]) for m in range(1, 13)]
            for scope, group, vals in groups:
                res = describe(vals, mc, cv_defined=cv_ok)
                for stat_name, value in res.items():
                    rows.append(dict(variant=variant, series=series, scope=scope,
                                     group=str(group), statistic=stat_name, value=value))
    return pd.DataFrame(rows)


# ---- annual and monthly features --------------------------------------------
def annual_features(feat, mc):
    """Within-year summary of the main per-day series, complete valid years only."""
    s = variant_series(feat, "main")
    rows = []
    for year, grp in s.groupby(feat["year"]):
        in_year = feat.loc[grp.index]
        if len(grp) != 12 or grp.isna().any():
            continue
        x = grp.to_numpy()
        rows.append(dict(
            year=int(year), n_months=12, mean_per_day=x.mean(), median_per_day=np.median(x),
            sd_per_day=x.std(ddof=1), cv_within_year=x.std(ddof=1) / x.mean(),
            p10_per_day=np.percentile(x, 10), p90_per_day=np.percentile(x, 90),
            iqr_per_day=np.percentile(x, 75) - np.percentile(x, 25),
            skewness=stats.skew(x, bias=False),
            touches_covid=bool(in_year["in_covid_window"].any()),
            has_flagged_month=bool(in_year["is_flagged"].any())))
    return pd.DataFrame(rows)


def monthly_features(feat, mc):
    """Past-only feature: value / median of the same calendar month in EARLIER years.

    It includes long-run growth (a growing series sits above its past). Module 04
    provides the seasonally adjusted version."""
    s = variant_series(feat, "main")
    month = feat["month_of_year"]
    need = mc["min_past_years"]
    past_median = s.groupby(month).transform(
        lambda x: x.shift(1).expanding(min_periods=need).median())
    past_n = s.groupby(month).transform(lambda x: x.shift(1).expanding().count())
    out = pd.DataFrame(index=feat.index)
    out["rel_to_past_same_month_median"] = s / past_median
    out["past_same_month_n"] = past_n.astype(int)
    return out


def truncation_test(feat, mc):
    """Features of the first n months must not change when later months are removed."""
    cut = max(36, int(len(feat) * 0.6))
    full = monthly_features(feat, mc)
    part = monthly_features(feat.iloc[:cut], mc)
    cols = list(full.columns)
    bad = [c for c in cols if not np.allclose(part[c].to_numpy(float),
                                              full[c].iloc[:cut].to_numpy(float),
                                              equal_nan=True)]
    return dict(status="FAILED" if bad else "PASSED", cut_month=ym([feat.index[cut - 1]])[0],
                columns_checked=cols, columns_failing=bad)


# ---- covariance with covariates ---------------------------------------------
def pair_stats(x, y):
    ok = x.notna() & y.notna()
    x, y = x[ok].to_numpy(float), y[ok].to_numpy(float)
    if len(x) < 3 or x.std() == 0 or y.std() == 0:
        return None
    return dict(n=len(x), covariance=float(np.cov(x, y, ddof=1)[0, 1]),
                pearson=float(stats.pearsonr(x, y)[0]),
                spearman=float(stats.spearmanr(x, y)[0]))


def covariance_block(feat, data, cfg, mc, rep):
    """Covariance with temperature (monthly) and GDP growth (annual). Never invented."""
    rows, status = [], {}

    def add(variant, series, group, res):
        for k, v in res.items():
            rows.append(dict(variant=variant, series=series, scope="covariance",
                             group=group, statistic=k, value=v))

    # weather: monthly pairs
    if "temp_c" in feat.columns and feat["temp_c"].notna().sum() >= mc["covariance_min_obs"]:
        for variant, d in data.items():
            for series in SERIES:
                res = pair_stats(d[series], feat["temp_c"])
                if res:
                    add(variant, series, "temp_c", res)
        status["weather"] = "computed (association only, not causal)"
    else:
        status["weather"] = "not provided"

    # GDP: annual pairs, never repeated across months
    spec = (cfg.get("additional_inputs") or {}).get("macro_annual", {})
    need = spec.get("min_years", 10)
    if "gdp_real_annual" in feat.columns and feat["gdp_real_annual"].notna().any():
        gdp = feat.groupby("year")["gdp_real_annual"].first()
        done = False
        for variant in ("main", "covid_masked"):
            if variant not in data:
                continue
            per_day = data[variant]["per_day"]
            annual = per_day.groupby(feat["year"]).agg(["mean", "count"])
            annual = annual[annual["count"] == 12]["mean"]
            years = annual.index.intersection(gdp.dropna().index)
            consecutive = [y for y in years if y - 1 in years]
            growth = pd.DataFrame({
                "demand": [np.log(annual[y] / annual[y - 1]) for y in consecutive],
                "gdp": [np.log(gdp[y] / gdp[y - 1]) for y in consecutive]},
                index=consecutive)
            if len(years) < need:
                continue
            res = pair_stats(growth["demand"], growth["gdp"])
            if res:
                add(variant, "annual_log_growth", "gdp_real", res)
                done = True
        if done:
            status["gdp"] = "computed on annual log growth (association only)"
        else:
            status["gdp"] = f"fewer than {need} annual observations: not computed"
            rep["warnings"].append(f"GDP covariance skipped: fewer than {need} usable years")
    else:
        status["gdp"] = "not provided"
    return pd.DataFrame(rows), status


# ---- validation -------------------------------------------------------------
def validation(feat, data, table, mc, rep):
    """Robust vs nonrobust summaries, variant sensitivity, trend dominance."""
    pick = lambda v, s, st, scope="all", g="all": float(table[
        (table.variant == v) & (table.series == s) & (table.scope == scope)
        & (table.group == g) & (table.statistic == st)]["value"].iloc[0])
    out = dict(robust_vs_nonrobust={}, variant_sensitivity={}, trend={}, month_coverage={})

    for variant in data:
        mean, med, tm = (pick(variant, "per_day", k) for k in ("mean", "median", "trimmed_mean"))
        sd, rsd = pick(variant, "per_day", "sd"), pick(variant, "per_day", "robust_sd")
        gap = (mean - med) / med * 100 if med else np.nan
        ratio = sd / rsd if rsd else np.nan
        out["robust_vs_nonrobust"][variant] = dict(
            mean_minus_median_pct=gap, mean_minus_trimmed_pct=(mean - tm) / tm * 100 if tm else np.nan,
            sd_over_robust_sd=ratio)
        if pd.notna(gap) and abs(gap) > mc["robust_gap_warn_pct"]:
            rep["warnings"].append(
                f"{variant}: mean differs from median by {gap:.1f}% (skewed or trending data)")
        if pd.notna(ratio) and ratio > mc["robust_sd_ratio_warn"]:
            rep["warnings"].append(
                f"{variant}: sd is {ratio:.2f}x the robust sd (heavy tails or outliers)")

        share = data[variant]["trend_variance_share"]
        out["trend"][variant] = dict(slope_gwh_per_day_per_month=data[variant]["slope_per_month"],
                                     trend_share_of_variance=share,
                                     cv_per_day=pick(variant, "per_day", "cv"),
                                     sd_relative_to_trend=pick(variant, "rel_to_trend", "sd"))
        if pd.notna(share) and share > mc["trend_variance_warn"]:
            rep["warnings"].append(
                f"{variant}: the linear trend explains {share:.0%} of the variance, so the raw "
                "variance and CV mostly measure growth: use the rel_to_trend statistics")

    if "main" in data:
        for variant in data:
            if variant == "main":
                continue
            diff = {}
            for st in ("mean", "median", "sd", "cv"):
                a, b = pick("main", "per_day", st), pick(variant, "per_day", st)
                diff[st] = (b - a) / a * 100 if a else np.nan
                if pd.notna(diff[st]) and abs(diff[st]) > mc["sensitivity_warn_pct"]:
                    rep["warnings"].append(
                        f"{st} changes by {diff[st]:.1f}% between main and {variant}")
            out["variant_sensitivity"][variant] = dict(change_pct_vs_main=diff)

    first = list(data)[0]
    counts = table[(table.variant == first) & (table.series == "per_day")
                   & (table.scope == "month_of_year") & (table.statistic == "n")]
    short = counts[counts["value"] < mc["min_n"]]["group"].tolist()
    out["month_coverage"] = dict(
        variant=first, n_per_month={g: int(v) for g, v in zip(counts["group"], counts["value"])},
        months_below_min_n=short)
    if short:
        rep["warnings"].append(f"month(s) {short} have fewer than {mc['min_n']} observations "
                               f"in variant '{first}': statistics left empty")
    return out


# ---- figures ----------------------------------------------------------------
def style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def year_groups(feat, values, n_groups):
    """Split the years that have data into n contiguous periods of near-equal length."""
    years = np.sort(feat.loc[values.notna(), "year"].unique())
    n_groups = max(1, min(int(n_groups), len(years)))
    out = []
    for chunk in np.array_split(years, n_groups):
        label = f"{chunk[0]}" if chunk[0] == chunk[-1] else f"{chunk[0]}-{chunk[-1]}"
        out.append((label, feat["year"].isin(chunk).to_numpy()))
    return out


def histogram_panel(ax, values, groups, label, mc, mean, median):
    """Histogram stacked by period, with mean and median lines."""
    from matplotlib.colors import LinearSegmentedColormap
    x = values.dropna().to_numpy()
    edges = np.histogram_bin_edges(x, bins=mc["histogram_bins"])
    if len(groups) > 1:
        cmap = LinearSegmentedColormap.from_list("period", ["#cfe3ea", TEAL, "#173f50"])
        colors = [cmap(i / (len(groups) - 1)) for i in range(len(groups))]
        parts = [values[mask].dropna().to_numpy() for _, mask in groups]
        ax.hist(parts, bins=edges, stacked=True, color=colors, edgecolor="white",
                label=[g for g, _ in groups])
    else:
        ax.hist(x, bins=edges, color=TEAL, edgecolor="white")
    ax.axvline(mean, color=ORANGE, lw=1.8, label="Mean")
    ax.axvline(median, color="black", lw=1.2, ls="--", label="Median")
    ax.set_xlabel(label)
    ax.set_ylabel("Number of months")
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.legend(frameon=False, fontsize=8, loc="best")
    style(ax)


def boxplot_panel(ax, values, month, ylabel):
    pos, groups = [], []
    for m in range(1, 13):
        v = values[month == m].dropna().to_numpy()
        if len(v):
            pos.append(m)
            groups.append(v)
    ax.boxplot(groups, positions=pos, widths=0.6, showfliers=True,
               medianprops=dict(color=ORANGE), flierprops=dict(markersize=3))
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(MONTH_LABELS)
    ax.set_xlabel("Month of year")
    ax.set_ylabel(ylabel)
    style(ax)


def make_figures(feat, data, table, mc, cfg, run_dir):
    import matplotlib
    matplotlib.use(cfg["run"].get("matplotlib_backend", "Agg"))
    import matplotlib.pyplot as plt

    dpi = cfg["run"].get("figure_dpi", 150)
    first = "main" if "main" in data else list(data)[0]
    d, month = data[first], feat["month_of_year"]
    get = lambda s, st: float(table[(table.variant == first) & (table.series == s)
                                    & (table.scope == "all") & (table.statistic == st)]["value"].iloc[0])
    paths = []
    groups = year_groups(feat, d["per_day"], mc["histogram_year_groups"])

    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    histogram_panel(axes[0], d["per_day"], groups, "Consumption (GWh per day)", mc,
                    get("per_day", "mean"), get("per_day", "median"))
    axes[0].set_title("Distribution and central tendency")
    boxplot_panel(axes[1], d["per_day"], month, "GWh per day")
    axes[1].set_title("Within-month dispersion")
    fig.suptitle(f"Descriptive statistics ({first} run, {d['per_day'].notna().sum()} months)",
                 fontsize=10, y=1.0)
    fig.tight_layout()
    p = run_dir / "figures" / f"{NAME}_distribution.png"
    fig.savefig(p, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    paths.append(p)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    rel = d["rel_to_trend"] * 100
    histogram_panel(axes[0], rel, groups, "Deviation from linear trend (%)", mc,
                    get("rel_to_trend", "mean") * 100, get("rel_to_trend", "median") * 100)
    axes[0].set_title("Trend-adjusted distribution")
    boxplot_panel(axes[1], rel, month, "Deviation from trend (%)")
    axes[1].axhline(0, color="grey", lw=0.8)
    axes[1].set_title("Trend-adjusted dispersion by month")
    fig.tight_layout()
    p = run_dir / "figures" / f"{NAME}_detrended.png"
    fig.savefig(p, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    paths.append(p)
    return paths, [g for g, _ in groups]


# ---- main -------------------------------------------------------------------
def print_summary(rep, outputs=None):
    line = "=" * 70
    print(f"\n{line}\nSTAGE 03 - {rep['status']}\n{line}")
    if rep.get("run_id"):
        print(f"Run: {rep['run_id']}")
    if rep.get("variants"):
        for v, info in rep["variants"].items():
            print(f"  {v}: {info['n_months']} months, mean {info['mean_gwh_per_day']:.2f} GWh/day, "
                  f"CV {info['cv']:.3f}, trend explains {info['trend_variance_share']:.0%} of variance")
        print(f"Leakage check: {rep['leakage_check']['status']}")
        print(f"Covariates: {rep['covariance_status']}")
    for kind in ("errors", "warnings"):
        if rep[kind]:
            print(f"\n{kind.upper()}:")
            for item in rep[kind]:
                print(f"  - {item}")
    if outputs:
        print("\nOutputs:")
        for p in outputs:
            print(f"  {p}")


def run(config_path, run_id=None, module_cfg=None):
    started = now_utc()
    mc = {**MODULE_CONFIG, **(module_cfg or {})}
    rep = {"stage": STAGE, "status": "FAILED", "errors": [], "warnings": []}
    run_dir = manifest = manifest_path = None
    outputs = []
    try:
        cfg, root, _ = load_config(config_path)
        out_root = resolve(root, cfg["run"]["output_root"])
        run_dir = find_run(out_root, run_id)
        rep["run_id"] = run_dir.name
        manifest_path, manifest = read_manifest(run_dir, cfg)
        check_previous_stages(manifest)
        for sub in ("features", "figures", "metrics"):
            (run_dir / sub).mkdir(exist_ok=True)

        feat = load_features(run_dir)
        data = build_variants(feat, mc)
        table = statistics_table(feat, data, mc)
        cov, cov_status = covariance_block(feat, data, cfg, mc, rep)
        rep["covariance_status"] = cov_status
        table = pd.concat([table, cov], ignore_index=True)
        rep["validation"] = validation(feat, data, table, mc, rep)

        monthly = monthly_features(feat, mc)
        rep["leakage_check"] = truncation_test(feat, mc)
        if rep["leakage_check"]["status"] == "FAILED":
            rep["errors"].append("Leakage check failed for: "
                                 + ", ".join(rep["leakage_check"]["columns_failing"]))
            raise StageFailure("")
        annual = annual_features(feat, mc)

        # variant summary for the console and the metrics file
        rep["variants"] = {}
        for v, d in data.items():
            sel = table[(table.variant == v) & (table.series == "per_day")
                        & (table.scope == "all")].set_index("statistic")["value"]
            rep["variants"][v] = dict(
                n_months=int(sel["n"]), mean_gwh_per_day=float(sel["mean"]),
                cv=float(sel["cv"]), trend_variance_share=float(d["trend_variance_share"]))
        rep["masked_months_main"] = ym(feat.index[feat["is_masked"]])
        rep["annual_profiles_complete"] = annual["year"].tolist()

        paths = {
            "table": run_dir / "features" / f"{NAME}.csv",
            "monthly": run_dir / "features" / f"{NAME}_monthly.csv",
            "annual": run_dir / "features" / f"{NAME}_annual.csv"}
        table.to_csv(paths["table"], index=False)
        m = monthly.reset_index()
        m["month"] = m["month"].dt.strftime("%Y-%m-%d")
        m.to_csv(paths["monthly"], index=False)
        annual.to_csv(paths["annual"], index=False)
        figure_paths, rep["histogram_year_groups"] = make_figures(feat, data, table, mc, cfg, run_dir)
        outputs += list(paths.values()) + figure_paths

        missing_cov = [k for k, v in cov_status.items() if v.startswith("not")]
        if missing_cov and mc["partial_if_covariates_missing"]:
            rep["status"] = "PARTIAL"
            rep["partial_reason"] = f"covariate(s) not provided: {missing_cov}"
        else:
            rep["status"] = "SUCCEEDED"
        rep["module_config"] = mc
    except StageFailure as exc:
        if str(exc):
            rep["errors"].append(str(exc))
        rep["status"] = "FAILED"
    except KeyError as exc:
        rep["errors"].append(f"missing config key or column: {exc}")
        rep["status"] = "FAILED"

    rep["started_at"], rep["finished_at"] = started, now_utc()
    if run_dir is None:
        print_summary(rep)
        return 1
    (run_dir / "metrics").mkdir(exist_ok=True)
    metrics = run_dir / "metrics" / f"{NAME}.json"
    metrics.write_text(json.dumps(rep, indent=2, default=json_default), encoding="utf-8")
    outputs.append(metrics)
    if manifest is not None:
        manifest.setdefault("stages", {})[STAGE] = dict(
            status=rep["status"], started_at=started, finished_at=rep["finished_at"],
            warnings=rep["warnings"], errors=rep["errors"],
            leakage_check=rep.get("leakage_check", {}).get("status"),
            partial_reason=rep.get("partial_reason"), outputs=[str(p) for p in outputs])
        manifest_path.write_text(json.dumps(manifest, indent=2, default=json_default),
                                 encoding="utf-8")
    print_summary(rep, outputs)
    return 0 if rep["status"] != "FAILED" else 1


def main():
    ap = argparse.ArgumentParser(description="Stage 03: descriptive statistics")
    ap.add_argument("--config", default=str(MODELS / "config.yaml"))
    ap.add_argument("--run-id", default=None, help="default: the newest run folder")
    args = ap.parse_args()
    sys.exit(run(args.config, args.run_id))


if __name__ == "__main__":
    main()