#!/usr/bin/env python3
"""Stage 02 - shared base features for every criterion module.

Reads the run's validated_monthly.csv (stage 01) and builds, once, the features
that modules 03-12 share, so no module computes them differently:

  calendar    year, month_of_year, month_index, month_sin/cos, days_in_month,
              weekend_days, public_holidays_weekday, working_days
  religious   ramadan_share, eid_days (arithmetic Hijri calendar, convertdate)
  per-day     value_per_day (masked months stay empty), value_per_day_sensitivity
  lags        value_per_day_lag1 / lag2 / lag12
  rolling     value_per_day_roll3 (past-only; the window is set in the config)
  additional  joined ONLY if the input passed stage 01: weather (temperature,
              approximate degree-days, past-only anomaly), annual macro data,
              COVID stringency, production context

Guarantees: deterministic, no value is ever invented, and no feature of month t
uses data after t. The last point is verified at every run by a truncation test:
the features are rebuilt on the first 60% of the series and must equal the
features of the full run for those months.

Usage (from the Behavior folder, virtual environment active):
    python models/feature_base.py                    # newest run folder
    python models/feature_base.py --run-id behavior_20261130T152411Z
Requires ingest_validate.py in the same folder (it shares helper functions)."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from ingest_validate import (StageFailure, json_default, load_config, now_utc,
                             resolve, ym)

STAGE = "02_feature_base"
CARRIED = ["value_gwh", "value_main", "value_sensitivity", "quality_policy",
           "is_flagged", "is_masked", "in_covid_window"]


# ---- locating the run -------------------------------------------------------
def find_run(out_root, run_id):
    if run_id:
        run_dir = out_root / run_id
        if not (run_dir / "features" / "validated_monthly.csv").exists():
            raise StageFailure(f"No validated_monthly.csv in {run_dir}: run stage 01 first")
        return run_dir
    candidates = sorted((d for d in out_root.glob("*")
                         if (d / "features" / "validated_monthly.csv").exists()), reverse=True)
    if not candidates:
        raise StageFailure(f"No run folder with validated_monthly.csv in {out_root}: run stage 01 first")
    return candidates[0]


def read_manifest(run_dir, cfg):
    path = run_dir / cfg["run"].get("manifest_file", "run_manifest.json")
    if not path.exists():
        raise StageFailure(f"No manifest in {run_dir}: run stage 01 first")
    manifest = json.loads(path.read_text(encoding="utf-8"))
    stage1 = manifest.get("stages", {}).get("01_ingest_validate", {})
    if stage1.get("status") not in ("SUCCEEDED", "PARTIAL"):
        raise StageFailure(
            f"Stage 01 status is {stage1.get('status')!r}: fix it (or disable the failing "
            "additional input) before running stage 02")
    return path, manifest


def load_base(run_dir):
    base = pd.read_csv(run_dir / "features" / "validated_monthly.csv", parse_dates=["month"])
    base = base.set_index("month")
    full = pd.date_range(base.index.min(), base.index.max(), freq="MS", name="month")
    if not base.index.equals(full):
        raise StageFailure("validated_monthly.csv is not a regular monthly series")
    return base[CARRIED].copy()


# ---- calendar (depends only on dates, never on the data) --------------------
def hijri_days(days):
    """Hijri (month, day) of each Gregorian day, arithmetic calendar."""
    try:
        from convertdate import islamic
    except ImportError:
        raise StageFailure("convertdate is not installed: pip install convertdate")
    pairs = [islamic.from_gregorian(d.year, d.month, d.day)[1:] for d in days]
    return np.array([p[0] for p in pairs]), np.array([p[1] for p in pairs]), islamic


def holiday_dates(cfg, days, islamic):
    """Set of official public-holiday dates (fixed and Islamic) inside `days`."""
    hol = cfg["features"].get("holidays", {})
    dates = set()
    for rule in hol.get("fixed_national", []):
        for year in range(days[0].year, days[-1].year + 1):
            if rule.get("from", -1e9) <= year <= rule.get("to", 1e9):
                dates.add(pd.Timestamp(year=year, month=rule["month"], day=rule["day"]))
    hijri_first = islamic.from_gregorian(days[0].year, days[0].month, days[0].day)[0] - 1
    hijri_last = islamic.from_gregorian(days[-1].year, days[-1].month, days[-1].day)[0] + 1
    for rule in hol.get("islamic", []):
        for hy in range(hijri_first, hijri_last + 1):
            y, m, d = islamic.to_gregorian(hy, rule["month"], rule["day"])
            for k in range(rule.get("days", 1)):
                dates.add(pd.Timestamp(y, m, d) + pd.Timedelta(days=k))
    return {d for d in dates if days[0] <= d <= days[-1]}


def calendar_features(months, cfg):
    feat_cfg = cfg["features"]
    days = pd.date_range(months[0], months[-1] + pd.offsets.MonthEnd(0), freq="D")
    daily = pd.DataFrame(index=days)
    daily["is_weekend"] = daily.index.weekday.isin(feat_cfg.get("weekend_days", [5, 6]))
    h_month, h_day, islamic = hijri_days(days)

    rm = feat_cfg.get("ramadan_eid", {})
    daily["is_ramadan"] = (h_month == 9) if rm.get("enabled", True) else False
    fitr = (h_month == 10) & (h_day <= rm.get("eid_fitr_days", 3))
    adha = (h_month == 12) & (h_day >= 10) & (h_day < 10 + rm.get("eid_adha_days", 2))
    daily["is_eid"] = (fitr | adha) if rm.get("enabled", True) else False

    if feat_cfg.get("holidays", {}).get("enabled", True):
        holidays = holiday_dates(cfg, days, islamic)
    else:
        holidays = set()
    daily["is_holiday"] = daily.index.isin(list(holidays))
    daily["is_holiday_weekday"] = daily["is_holiday"] & ~daily["is_weekend"]

    month_key = daily.index.to_period("M").to_timestamp()
    g = daily.groupby(month_key)
    out = pd.DataFrame(index=months)
    out["year"] = months.year
    out["month_of_year"] = months.month
    out["month_index"] = np.arange(len(months))
    out["month_sin"] = np.sin(2 * np.pi * months.month / 12)
    out["month_cos"] = np.cos(2 * np.pi * months.month / 12)
    out["days_in_month"] = months.days_in_month
    out["weekend_days"] = g["is_weekend"].sum().reindex(months).astype(int)
    out["public_holidays_weekday"] = g["is_holiday_weekday"].sum().reindex(months).astype(int)
    out["working_days"] = (out["days_in_month"] - out["weekend_days"]
                           - out["public_holidays_weekday"])
    out["ramadan_share"] = (g["is_ramadan"].sum() / g["is_ramadan"].count()).reindex(months)
    out["eid_days"] = g["is_eid"].sum().reindex(months).astype(int)
    return out


# ---- data-dependent features (every one must be past-only) ------------------
def derived_features(base, cfg, weather=None):
    """Per-day series, lags, rolling means and the weather anomaly. Past-only."""
    f_cfg = cfg["features"]
    if not f_cfg.get("per_day", True):
        raise StageFailure("features.per_day: false is not supported; modules expect per-day values")
    days = base.index.days_in_month
    out = pd.DataFrame(index=base.index)
    out["value_per_day"] = base["value_main"] / days
    out["value_per_day_sensitivity"] = base["value_sensitivity"] / days
    for k in f_cfg.get("lags", [1, 2, 12]):
        out[f"value_per_day_lag{k}"] = out["value_per_day"].shift(k)
    series = out["value_per_day"] if f_cfg.get("rolling_include_current", True) \
        else out["value_per_day"].shift(1)
    for w in f_cfg.get("rolling_windows", [3]):
        out[f"value_per_day_roll{w}"] = series.rolling(w, min_periods=w).mean()
    if weather is not None:
        out = out.join(weather_features(base.index, weather, cfg))
    return out


def weather_features(months, weather, cfg):
    spec = cfg["additional_inputs"]["weather_monthly"]
    temp = weather.set_index("month")["temp_c"].reindex(months)
    days = months.days_in_month
    out = pd.DataFrame(index=months)
    out["temp_c"] = temp
    # Approximation: degree-days from the MONTHLY MEAN. True degree-days sum
    # daily values, so this understates months that mix hot and mild days.
    out["cdd_approx"] = days * np.clip(temp - spec.get("cdd_base_c", 24), 0, None)
    out["hdd_approx"] = days * np.clip(spec.get("hdd_base_c", 18) - temp, 0, None)
    need = spec.get("temp_anomaly_min_years", 3)
    by_month = temp.groupby(months.month)
    if spec.get("temp_anomaly_baseline", "past_years_only") == "past_years_only":
        clim = by_month.transform(lambda s: s.shift(1).expanding(min_periods=need).mean())
    else:
        clim = by_month.transform("mean")
    out["temp_anomaly"] = temp - clim
    return out


def join_additional(feat, months, run_dir, additional):
    """Join validated additional inputs; returns the frame and a status map."""
    status, feat = {}, feat.copy()
    folder = run_dir / "features"
    for name, info in additional.items():
        if info.get("status") != "SUCCEEDED":
            status[name] = "not provided" if info.get("status") == "PARTIAL" else info.get("status")
            continue
        df = pd.read_csv(folder / f"validated_{name}.csv")
        if name == "weather_monthly":
            status[name] = "joined in derived features"
        elif name == "macro_annual":
            by = df.set_index("year")
            year = pd.Series(months.year, index=months)
            feat["gdp_real_annual"] = year.map(by["gdp_real"]).to_numpy()
            feat["population_annual"] = year.map(by["population"]).to_numpy()
            feat["gdp_per_capita_annual"] = feat["gdp_real_annual"] / feat["population_annual"]
            feat["gdp_real_annual_lag1y"] = (year - 1).map(by["gdp_real"]).to_numpy()
            feat["population_annual_lag1y"] = (year - 1).map(by["population"]).to_numpy()
            feat["macro_publication_date"] = year.map(by["publication_date"]).to_numpy()
            status[name] = "joined (annual values repeated across months)"
        elif name == "covid_stringency":
            df["month"] = pd.to_datetime(df["month"])
            feat["covid_stringency"] = df.set_index("month")["stringency"].reindex(months).to_numpy()
            status[name] = "joined"
        elif name == "production_context":
            df["month"] = pd.to_datetime(df["month"])
            by = df.set_index("month")
            for col in ("production_gwh", "production_minus_demand_gwh", "ratio"):
                feat["production_ratio" if col == "ratio" else col] = by[col].reindex(months).to_numpy()
            status[name] = "joined (context only)"
        else:
            status[name] = "validated, not used by stage 02"
    return feat, status


# ---- checks -----------------------------------------------------------------
def past_only_columns(feat, cfg):
    cols = [c for c in feat.columns
            if ("_lag" in c and "lag1y" not in c) or "_roll" in c]
    spec = (cfg.get("additional_inputs") or {}).get("weather_monthly", {})
    if "temp_anomaly" in feat.columns and \
            spec.get("temp_anomaly_baseline", "past_years_only") == "past_years_only":
        cols.append("temp_anomaly")
    return cols


def truncation_test(base, cfg, weather, cols):
    """Features of the first n months must not change when later months are removed."""
    cut = max(36, int(len(base) * 0.6))
    full = derived_features(base, cfg, weather)
    part = derived_features(base.iloc[:cut], cfg, weather)
    bad = [c for c in cols if not np.allclose(part[c].to_numpy(), full[c].iloc[:cut].to_numpy(),
                                              equal_nan=True)]
    return dict(status="FAILED" if bad else "PASSED", cut_month=ym([base.index[cut - 1]])[0],
                columns_checked=cols, columns_failing=bad)


def sanity_checks(feat, warnings):
    complete = feat.groupby("year")["month_of_year"].count()
    complete = complete[complete == 12].index
    total = feat.loc[feat["year"].isin(complete)].groupby("year").apply(
        lambda d: (d["ramadan_share"] * d["days_in_month"]).sum(), include_groups=False)
    odd = total[(total < 28) | (total > 31)]
    if len(odd):
        warnings.append(f"Ramadan lasts {odd.round(1).to_dict()} day(s) in these full years "
                        "(expected 29-30): check the Hijri conversion")
    if (feat["working_days"] <= 0).any():
        warnings.append("some months have no working day: check the holiday rules")


CATALOG = [
    ("value_gwh", "carried", "stage-01 value as received (GWh)", False),
    ("value_main", "carried", "value used in the main run; empty = masked", False),
    ("value_sensitivity", "carried", "value used in the sensitivity run", False),
    ("quality_policy", "carried", "keep / flag / mask from the flag policy", False),
    ("is_flagged", "carried", "used but flagged", False),
    ("is_masked", "carried", "masked (never scored)", False),
    ("in_covid_window", "carried", "month inside the config COVID window", False),
    ("year", "calendar", "calendar year", False),
    ("month_of_year", "calendar", "1-12", False),
    ("month_index", "calendar", "0 for the first month", False),
    ("month_sin", "calendar", "sin(2*pi*month/12)", False),
    ("month_cos", "calendar", "cos(2*pi*month/12)", False),
    ("days_in_month", "calendar", "28-31", False),
    ("weekend_days", "calendar", "days on the config weekend", False),
    ("public_holidays_weekday", "calendar", "official holidays falling Mon-Fri", False),
    ("working_days", "calendar", "days - weekend - weekday holidays", False),
    ("ramadan_share", "religious", "share of the month's days in Ramadan", False),
    ("eid_days", "religious", "days of Eid al-Fitr and Eid al-Adha", False),
    ("value_per_day", "per-day", "value_main / days_in_month (GWh/day)", False),
    ("value_per_day_sensitivity", "per-day", "value_sensitivity / days_in_month", False),
    ("temp_c", "weather", "monthly mean temperature", False),
    ("cdd_approx", "weather", "degree-days above the CDD base, from the monthly mean", False),
    ("hdd_approx", "weather", "degree-days below the HDD base, from the monthly mean", False),
    ("temp_anomaly", "weather", "temperature minus the past years' same-month mean", False),
    ("covid_stringency", "additional", "COVID stringency index (0-100); empty where not provided", False),
    ("production_gwh", "additional", "production, context only", False),
    ("production_minus_demand_gwh", "additional", "production minus consumption", False),
    ("production_ratio", "additional", "production / consumption", False),
    ("gdp_real_annual", "additional", "annual GDP repeated across the year's months", False),
    ("population_annual", "additional", "annual population repeated across months", False),
    ("gdp_per_capita_annual", "additional", "annual GDP / population", False),
    ("gdp_real_annual_lag1y", "additional", "previous year's GDP", False),
    ("population_annual_lag1y", "additional", "previous year's population", False),
    ("macro_publication_date", "additional", "publication date of the annual figures", False),
]


def describe(feat):
    known = {name: (group, text) for name, group, text, _ in CATALOG}
    catalog = {}
    for col in feat.columns:
        if col in known:
            group, text = known[col]
        elif "_lag" in col:
            group, text = "lag", "per-day value k months earlier (empty if masked or too early)"
        elif "_roll" in col:
            group, text = "rolling", "rolling mean of the per-day value (needs a full window)"
        else:
            group, text = "other", ""
        valid = feat[col].notna()
        catalog[col] = dict(group=group, description=text, n_missing=int((~valid).sum()),
                            first_valid_month=ym([feat.index[valid.argmax()]])[0] if valid.any() else None)
    return catalog


# ---- main -------------------------------------------------------------------
def run(config_path, run_id=None):
    started = now_utc()
    rep = {"stage": STAGE, "status": "FAILED", "errors": [], "warnings": []}
    run_dir = manifest = manifest_path = None
    try:
        cfg, root, _ = load_config(config_path)
        out_root = resolve(root, cfg["run"]["output_root"])
        run_dir = find_run(out_root, run_id)
        manifest_path, manifest = read_manifest(run_dir, cfg)
        rep["run_id"] = run_dir.name
        base = load_base(run_dir)
        additional = manifest["stages"]["01_ingest_validate"].get("additional_inputs", {})

        weather = None
        if additional.get("weather_monthly", {}).get("status") == "SUCCEEDED":
            weather = pd.read_csv(run_dir / "features" / "validated_weather_monthly.csv",
                                  parse_dates=["month"])

        calendar = calendar_features(base.index, cfg)
        derived = derived_features(base, cfg, weather)
        feat = pd.concat([base, calendar, derived], axis=1)
        feat, rep["additional_inputs"] = join_additional(feat, base.index, run_dir, additional)

        cols = past_only_columns(feat, cfg)
        rep["leakage_check"] = truncation_test(base, cfg, weather, cols)
        if rep["leakage_check"]["status"] == "FAILED":
            rep["errors"].append("Leakage check failed for: "
                                 + ", ".join(rep["leakage_check"]["columns_failing"]))
            raise StageFailure("")
        sanity_checks(feat, rep["warnings"])
        if weather is not None and cfg["additional_inputs"]["weather_monthly"].get(
                "temp_anomaly_baseline") == "full_sample":
            rep["warnings"].append("temp_anomaly uses the full sample: fine for description, "
                                   "NOT for out-of-sample validation")

        order = CARRIED + [c for c in feat.columns if c not in CARRIED]
        out = feat[order].reset_index()
        out["month"] = out["month"].dt.strftime("%Y-%m-%d")
        out_path = run_dir / "features" / "feature_base.csv"
        out.to_csv(out_path, index=False)
        rep.update(status="SUCCEEDED", rows=int(len(out)), n_columns=int(out.shape[1]),
                   first_month=ym([base.index[0]])[0], last_month=ym([base.index[-1]])[0],
                   catalog=describe(feat), output=str(out_path),
                   calendar_summary=dict(
                       ramadan_months=ym(feat.index[feat["ramadan_share"] > 0.5]),
                       min_working_days=int(feat["working_days"].min()),
                       max_working_days=int(feat["working_days"].max())))
    except StageFailure as exc:
        if str(exc):
            rep["errors"].append(str(exc))
        rep["status"] = "FAILED"
    except KeyError as exc:
        rep["errors"].append(f"missing config key or column: {exc}")
        rep["status"] = "FAILED"

    rep["started_at"], rep["finished_at"] = started, now_utc()
    if run_dir is None:                      # failed before a run folder was found
        print_summary(rep)
        return 1
    (run_dir / "metrics").mkdir(exist_ok=True)
    metrics = run_dir / "metrics" / "feature_base.json"
    metrics.write_text(json.dumps(rep, indent=2, default=json_default), encoding="utf-8")
    if manifest is not None:
        manifest.setdefault("stages", {})[STAGE] = dict(
            status=rep["status"], started_at=started, finished_at=rep["finished_at"],
            warnings=rep["warnings"], errors=rep["errors"],
            additional_inputs=rep.get("additional_inputs", {}),
            leakage_check=rep.get("leakage_check", {}).get("status"),
            outputs=[rep.get("output"), str(metrics)])
        manifest_path.write_text(json.dumps(manifest, indent=2, default=json_default),
                                 encoding="utf-8")
    print_summary(rep, metrics)
    return 0 if rep["status"] != "FAILED" else 1


def print_summary(rep, metrics=None):
    line = "=" * 70
    print(f"\n{line}\nSTAGE 02 - {rep['status']}\n{line}")
    if rep.get("rows"):
        print(f"Run: {rep['run_id']}\nFeatures: {rep['rows']} months x {rep['n_columns']} columns "
              f"({rep['first_month']} to {rep['last_month']})")
        lc = rep["leakage_check"]
        print(f"Leakage check: {lc['status']} ({len(lc['columns_checked'])} columns, "
              f"truncated at {lc['cut_month']})")
        print(f"Working days per month: {rep['calendar_summary']['min_working_days']} to "
              f"{rep['calendar_summary']['max_working_days']}")
        print("Additional inputs: " + ", ".join(f"{k}={v}" for k, v in rep["additional_inputs"].items()))
        empty = {c: v["n_missing"] for c, v in rep["catalog"].items() if v["n_missing"]}
        print(f"Columns with empty months: {empty}")
    for kind in ("errors", "warnings"):
        if rep[kind]:
            print(f"\n{kind.upper()}:")
            for item in rep[kind]:
                print(f"  - {item}")
    if rep.get("output"):
        print(f"\nOutputs:\n  {rep['output']}\n  {metrics}")


def main():
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description="Stage 02: shared base features")
    ap.add_argument("--config", default=str(here / "config.yaml"))
    ap.add_argument("--run-id", default=None, help="default: the newest run folder")
    args = ap.parse_args()
    sys.exit(run(args.config, args.run_id))


if __name__ == "__main__":
    main()