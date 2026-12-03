#!/usr/bin/env python3
"""Stage 01 - ingest and validate the monthly consumption series.

What it does, in order:
  1. load config.yaml and resolve every path from the project root
  2. read the CSV and map its columns to internal names
  3. validate dates, duplicates, gaps, values and the plausible range
  4. apply the flag policy (keep / flag / mask) to every month
  5. work out which years can be annual profiles, and check source changes
     and reference months
  6. validate each ADDITIONAL input (weather, macro, peak, production, COVID
     stringency) that is switched on in the config; a switched-off one is
     recorded as PARTIAL ("not provided") and nothing is invented
  7. freeze immutable, hash-named snapshots of every input file used
  8. write validated_monthly.csv, one validated_<input>.csv per additional
     input, a metrics JSON and a run_manifest.json entry

It fails loudly instead of fixing data silently: a problem is either a
documented policy decision (flag / mask) or an error that stops the run.

Usage (from the Behavior folder, virtual environment active):
    python models/ingest_validate.py
    python models/ingest_validate.py --config models/config.yaml --run-id my_run
"""
import argparse
import hashlib
import json
import os
import platform
import shutil
import stat
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

STAGE = "01_ingest_validate"
SEVERITY = {"keep": 0, "flag": 1, "mask": 2}
LEVELS = {v: k for k, v in SEVERITY.items()}
# config key in dataset.columns -> internal column name
ADDITIONAL_COLUMNS = {"data_flag": "data_flag", "provenance_flag": "provenance_flag",
                    "note": "data_note", "source": "source", "raw_row": "raw_row"}
OUTPUT_COLUMNS = ["month", "value_gwh", "value_main", "value_sensitivity",
                  "quality_policy", "is_flagged", "is_masked", "quality_reason",
                  "in_covid_window", "data_flag", "provenance_flag", "data_note",
                  "source", "raw_row", "source_id", "concept", "unit"]


class StageFailure(Exception):
    """The data cannot be used. Details are in the report's 'errors' list."""


def now_utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def ym(timestamps):
    return [t.strftime("%Y-%m") for t in timestamps]


# ---- config -----------------------------------------------------------------
def load_config(path):
    path = Path(path).resolve()
    if not path.exists():
        raise StageFailure(f"Config not found: {path}")
    with path.open(encoding="utf-8") as fh:
        cfg = yaml.safe_load(fh)
    missing = [k for k in ("paths", "dataset", "audit", "quality", "covid", "run")
               if k not in cfg]
    if missing:
        raise StageFailure(f"Config is missing section(s): {missing}")
    cols = cfg["dataset"].get("columns", {})
    for key in ("month", "value"):
        if key not in cols:
            raise StageFailure(f"Config dataset.columns.{key} is required")
    quality = cfg["quality"]
    for name in ("data_flag_policy", "provenance_flag_policy"):
        for value, action in (quality.get(name) or {}).items():
            if action not in SEVERITY:
                raise StageFailure(
                    f"quality.{name}.{value} = '{action}': must be keep, flag or mask")
    if quality.get("unmapped_value_action", "flag") not in SEVERITY:
        raise StageFailure("quality.unmapped_value_action must be keep, flag or mask")
    root = (path.parent / cfg["paths"]["project_root"]).resolve()
    return cfg, root, path


def resolve(root, relative):
    p = Path(relative)
    return p if p.is_absolute() else (root / p).resolve()


# ---- reading ----------------------------------------------------------------
def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_input(path):
    """Read a CSV; the delimiter (comma, semicolon, tab) is detected."""
    if not path.exists():
        raise StageFailure(f"Input file not found: {path}")
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        header = fh.readline()
    sep = max((",", ";", "\t"), key=header.count)
    for encoding in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return pd.read_csv(path, sep=sep, encoding=encoding), encoding
        except UnicodeDecodeError:
            continue
    raise StageFailure(f"Could not read {path.name} with any known encoding")


def standardize(raw, cols, rep):
    needed = [cols["month"], cols["value"]]
    missing = [c for c in needed if c not in raw.columns]
    if missing:
        raise StageFailure(f"Missing required column(s) in the input: {missing}")
    df = pd.DataFrame({"month_raw": raw[cols["month"]], "value_raw": raw[cols["value"]]})
    for key, internal in ADDITIONAL_COLUMNS.items():
        name = cols.get(key)
        if name and name in raw.columns:
            df[internal] = raw[name]
        else:
            df[internal] = np.nan
            rep["warnings"].append(
                f"Additional column '{name}' ({internal}) not found: filled with blanks")
    return df


# ---- validation -------------------------------------------------------------
def validate_series(df, cfg, rep):
    """Dates, duplicates, order, values, range. Returns df and a numeric series."""
    audit, errors, warnings = cfg["audit"], rep["errors"], rep["warnings"]

    dates = pd.to_datetime(df["month_raw"], errors="coerce")
    if dates.isna().any():
        raise StageFailure(f"{int(dates.isna().sum())} row(s) have a missing or unparseable date")
    df = df.copy()
    df["month"] = dates.dt.to_period("M").dt.to_timestamp()

    dup = df["month"].duplicated(keep=False)
    if dup.any():
        months = ym(sorted(df.loc[dup, "month"].unique()))
        if audit.get("fail_on_duplicates", True):
            errors.append(f"Duplicate month(s): {months}")
        else:
            warnings.append(f"Duplicate month(s) {months}: first occurrence kept")
            df = df[~df["month"].duplicated(keep="first")]

    if not df["month"].is_monotonic_increasing:
        warnings.append("Rows were not in chronological order: sorted")
        df = df.sort_values("month")
    df = df.reset_index(drop=True)

    expected_first = cfg["dataset"].get("expected_first_month")
    expected_last = cfg["dataset"].get("expected_last_month")
    first, last = df["month"].min().strftime("%Y-%m"), df["month"].max().strftime("%Y-%m")
    if expected_first and first != expected_first:
        errors.append(f"First month is {first}, config expects {expected_first}")
    if expected_last and last != expected_last:
        errors.append(f"Last month is {last}, config expects {expected_last}")

    num = pd.to_numeric(df["value_raw"], errors="coerce")
    nonnumeric = num.isna() & df["value_raw"].notna()
    if nonnumeric.any():
        errors.append(f"Non-numeric value(s) at {ym(df.loc[nonnumeric, 'month'])}")
    nonpositive = num <= 0
    if nonpositive.any():
        text = f"Zero or negative value(s) at {ym(df.loc[nonpositive, 'month'])}"
        if audit.get("fail_on_nonpositive", True):
            errors.append(text)
        else:
            warnings.append(text + ": masked")
    low, high = audit["plausible_range_gwh"]
    outside = ((num < low) | (num > high)) & ~nonpositive
    if outside.any():
        detail = {m: float(v) for m, v in zip(ym(df.loc[outside, "month"]), num[outside])}
        errors.append(f"Value(s) outside the plausible range [{low}, {high}] GWh: {detail}")

    rep["empty_values"] = ym(df.loc[df["value_raw"].isna(), "month"])
    if rep["empty_values"]:
        warnings.append(f"Empty value(s) at {rep['empty_values']}: masked")
    if errors:
        raise StageFailure("")
    df["value_gwh"] = num.where(~nonpositive)
    return df


def to_regular_index(df, cfg, rep):
    """Apply the analysis window, then reindex to one row per month."""
    start, end = cfg["dataset"].get("start"), cfg["dataset"].get("end")
    if start:
        df = df[df["month"] >= pd.Timestamp(start)]
    if end:
        df = df[df["month"] <= pd.Timestamp(end)]
    df = df.set_index("month")
    full = pd.date_range(df.index.min(), df.index.max(), freq="MS", name="month")
    gaps = full.difference(df.index)
    in_file = pd.Series(True, index=df.index).reindex(full, fill_value=False)
    df = df.reindex(full)
    df["in_file"] = in_file.to_numpy()
    rep["gap_months"] = ym(gaps)
    if len(gaps):
        text = f"{len(gaps)} missing month(s): {rep['gap_months']}"
        if cfg["audit"].get("fail_on_gaps", False):
            rep["errors"].append(text)
            raise StageFailure("")
        rep["warnings"].append(text + ": masked, interpolated for fitting only")
    return df


# ---- quality policy ---------------------------------------------------------
def map_policy(values, mapping, default, name, real, rep):
    """Translate a flag column into keep / flag / mask for each row."""
    result, unmapped = [], {}
    for value, is_real in zip(values, real):
        if not is_real:
            result.append("keep")
            continue
        key = None if pd.isna(value) or str(value).strip() == "" else str(value).strip()
        if key in mapping:
            result.append(mapping[key])
        else:
            result.append(default)
            label = key if key is not None else "<blank>"
            unmapped[label] = unmapped.get(label, 0) + 1
    if unmapped:
        rep["warnings"].append(
            f"{name}: value(s) not in the config policy {unmapped}: treated as '{default}'")
        rep.setdefault("unmapped_flag_values", {})[name] = unmapped
    return result


def apply_quality_policy(df, cfg, rep):
    q = cfg["quality"]
    default = q.get("unmapped_value_action", "flag")
    real = (df["in_file"] & df["value_gwh"].notna()).to_numpy()

    d_pol = map_policy(df["data_flag"], q.get("data_flag_policy") or {}, default,
                       "data_flag", real, rep)
    p_pol = map_policy(df["provenance_flag"], q.get("provenance_flag_policy") or {},
                       default, "provenance_flag", real, rep)
    severity = np.maximum([SEVERITY[x] for x in d_pol], [SEVERITY[x] for x in p_pol])
    policy = [LEVELS[s] for s in severity]

    reasons = []
    for i, is_real in enumerate(real):
        if not df["in_file"].iloc[i]:
            reasons.append("missing_month")
        elif not is_real:
            reasons.append("empty_or_invalid_value")
        else:
            parts = [f"{col}:{str(df[col].iloc[i]).strip()}"
                     for col, pol in (("data_flag", d_pol[i]), ("provenance_flag", p_pol[i]))
                     if pol != "keep"]
            reasons.append(";".join(parts))
    policy = ["mask" if not is_real else p for p, is_real in zip(policy, real)]

    df["quality_policy"] = policy
    df["quality_reason"] = reasons
    df["is_flagged"] = df["quality_policy"].eq("flag")
    df["is_masked"] = df["quality_policy"].eq("mask")
    df["value_main"] = df["value_gwh"].where(~df["is_masked"])

    sens = q.get("sensitivity_run", {})
    if sens.get("enabled", False):
        masked_in_sens = {"mask", *sens.get("mask_policies", [])}
        df["value_sensitivity"] = df["value_gwh"].where(~df["quality_policy"].isin(masked_in_sens))
    else:
        df["value_sensitivity"] = df["value_main"]

    lo, hi = (pd.Timestamp(cfg["covid"][k]) for k in ("start", "end"))
    df["in_covid_window"] = (df.index >= lo) & (df.index <= hi)
    return df


# ---- summaries --------------------------------------------------------------
def summarize(df, cfg, rep):
    audit = cfg["audit"]
    valid = df["value_main"].notna()
    if int(valid.sum()) < audit.get("min_months", 24):
        rep["errors"].append(
            f"Only {int(valid.sum())} usable month(s); config needs {audit['min_months']}")
        raise StageFailure("")

    first_ok, last_ok = valid.idxmax(), valid[::-1].idxmax()
    rep.update(
        first_month=df.index.min().strftime("%Y-%m"),
        last_month=df.index.max().strftime("%Y-%m"),
        months_total=int(len(df)),
        months_in_file=int(df["in_file"].sum()),
        months_usable=int(valid.sum()),
        value_min_gwh=float(df["value_gwh"].min()),
        value_max_gwh=float(df["value_gwh"].max()),
        data_flag_counts={str(k): int(v) for k, v in
                          df.loc[df["in_file"], "data_flag"].value_counts(dropna=False).items()},
        provenance_flag_counts={str(k): int(v) for k, v in
                                df.loc[df["in_file"], "provenance_flag"].value_counts(dropna=False).items()},
        policy_counts={k: int(v) for k, v in df["quality_policy"].value_counts().items()},
        masked_months={m: r for m, r in zip(ym(df.index[df["is_masked"]]),
                                            df.loc[df["is_masked"], "quality_reason"])},
        flagged_months={m: r for m, r in zip(ym(df.index[df["is_flagged"]]),
                                             df.loc[df["is_flagged"], "quality_reason"])},
        masked_leading_months=int((df.index < first_ok).sum()),
        masked_trailing_months=int((df.index > last_ok).sum()),
        masked_interior_months=int((~valid & (df.index > first_ok) & (df.index < last_ok)).sum()),
        covid_window=[cfg["covid"]["start"], cfg["covid"]["end"]],
        known_source_changes=cfg["dataset"].get("known_source_changes", []),
    )
    if rep["masked_trailing_months"] or rep["masked_leading_months"]:
        rep["warnings"].append(
            "Masked months at the start or end of the series are dropped from the "
            "STL fit, never extrapolated")

    # Which years can be annual profiles?
    shapes = (cfg.get("classification") or {}).get("annual_shapes", {})
    years = sorted(set(df.index.year))
    complete = [y for y in years
                if int(((df.index.year == y) & df["in_file"]).sum()) == 12]
    covid_years = sorted(set(df.index[df["in_covid_window"]].year))
    masked_years = sorted(set(df.index[df["is_masked"]].year))
    eligible = [y for y in complete
                if not (cfg["covid"].get("exclude_years_from_annual_branch", True)
                        and y in covid_years)
                and not (shapes.get("exclude_years_with_masked_months", True)
                         and y in masked_years)]
    needed = shapes.get("min_profiles_to_cluster", 10)
    rep["annual_profiles"] = dict(
        complete_years=complete, years_touching_covid=covid_years,
        years_with_masked_months=masked_years, eligible_years=eligible,
        n_eligible=len(eligible), min_profiles_to_cluster=needed,
        enough_to_cluster=len(eligible) >= needed)
    if len(eligible) < needed:
        rep["warnings"].append(
            f"Only {len(eligible)} annual profile(s) eligible, below {needed}: the "
            "annual branch will report 'not enough evidence to classify'")

    # Reference months (informational comparison with another series)
    ref = audit.get("reference_checks", {})
    if ref.get("enabled", False):
        tol, action = ref.get("tolerance_gwh", 1.0), ref.get("action_on_mismatch", "info")
        comparison = []
        for month, expected in (ref.get("team_revised_values") or {}).items():
            stamp = pd.Timestamp(month)
            if stamp not in df.index or pd.isna(df.loc[stamp, "value_gwh"]):
                comparison.append(dict(month=month, file=None, reference=expected, match=None))
                continue
            got = float(df.loc[stamp, "value_gwh"])
            match = abs(got - expected) <= tol
            comparison.append(dict(month=month, file=got, reference=expected, match=bool(match)))
            if not match and action in ("warn", "fail"):
                text = f"Reference month {month}: file {got} vs reference {expected}"
                if action == "fail":
                    rep["errors"].append(text)
                else:
                    rep["warnings"].append(text)
        rep["reference_comparison"] = comparison
        if rep["errors"]:
            raise StageFailure("")
    return df


# ---- snapshot and outputs ---------------------------------------------------
def make_snapshot(input_path, snapshot_dir):
    """Copy the input to a hash-named, read-only file. Never overwrites."""
    digest = sha256_file(input_path)
    snapshot_dir.mkdir(parents=True, exist_ok=True)
    target = snapshot_dir / f"{digest[:12]}_{input_path.name}"
    if target.exists():
        if sha256_file(target) != digest:
            raise StageFailure(f"Snapshot {target.name} exists but its content differs")
        state = "reused"
    else:
        shutil.copy2(input_path, target)
        os.chmod(target, stat.S_IREAD)
        state = "created"
    return dict(sha256=digest, path=str(target), state=state)


def json_default(obj):
    return obj.item() if hasattr(obj, "item") else str(obj)


def write_outputs(df, cfg, rep, run_dir):
    ds = cfg["dataset"]
    out = df.copy()
    out["source_id"], out["concept"], out["unit"] = ds["source_id"], ds["concept"], ds["unit"]
    out = out.reset_index()
    out["month"] = out["month"].dt.strftime("%Y-%m-%d")
    path = run_dir / "features" / "validated_monthly.csv"
    out[OUTPUT_COLUMNS].to_csv(path, index=False)
    return path


def write_manifest(run_dir, cfg, run_id, dataset_version, snapshot, config_sha, entry):
    path = run_dir / cfg["run"].get("manifest_file", "run_manifest.json")
    manifest = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    manifest.setdefault("created_at", now_utc())
    manifest.update(
        run_id=run_id, dataset_version=dataset_version,
        model_version=cfg["run"].get("model_version", "behavior_v1"),
        source_id=cfg["dataset"]["source_id"], concept=cfg["dataset"]["concept"],
        config_sha256=config_sha, input_snapshot=snapshot,
        python=platform.python_version(),
        packages=dict(pandas=pd.__version__, numpy=np.__version__, pyyaml=yaml.__version__))
    manifest.setdefault("stages", {})[STAGE] = entry
    path.write_text(json.dumps(manifest, indent=2, default=json_default), encoding="utf-8")
    return path


# ---- additional inputs --------------------------------------------------------
# Weather, annual macro data, hourly peak, production and COVID stringency are
# validated here ONLY when their switch in config.yaml is true. A disabled input
# gets status PARTIAL ("not provided"): nothing is ever invented to fill it.
class InputProblem(Exception):
    """An additional input cannot be used."""


def rnd(value, digits=2):
    return None if pd.isna(value) else round(float(value), digits)


def require_columns(raw, cols, required, extra=()):
    missing = [cols.get(k) or k for k in required
               if not cols.get(k) or cols[k] not in raw.columns]
    if missing:
        raise InputProblem(f"missing column(s) {missing}; the file has {list(raw.columns)}")
    df = pd.DataFrame({k: raw[cols[k]].to_numpy() for k in required})
    for k in extra:
        name = cols.get(k)
        df[k] = raw[name].to_numpy() if name and name in raw.columns else np.nan
    return df


def parse_months(series):
    dates = pd.to_datetime(series, errors="coerce")
    if dates.isna().any():
        raise InputProblem(f"{int(dates.isna().sum())} missing or unparseable date(s)")
    return dates.dt.to_period("M").dt.to_timestamp()


def parse_numbers(series, name, low, high):
    num = pd.to_numeric(series, errors="coerce")
    bad = num.isna() & series.notna()
    if bad.any():
        raise InputProblem(f"{int(bad.sum())} non-numeric value(s) in {name}")
    outside = num.notna() & ((num < low) | (num > high))
    if outside.any():
        raise InputProblem(
            f"{int(outside.sum())} value(s) in {name} outside [{low}, {high}] "
            f"(first: {num[outside].iloc[0]}): check the unit")
    return num


def check_duplicates(values, label):
    values = pd.Index(values)
    dup = values[values.duplicated()]
    if len(dup):
        raise InputProblem(f"duplicate {label}: {[str(d) for d in dup[:5]]}")


def check_coverage(index, expected, spec, info, label):
    if len(expected) == 0:
        return
    index = pd.DatetimeIndex(index)
    missing = expected.difference(index)
    ratio = 1 - len(missing) / len(expected)
    info["coverage"] = round(ratio, 3)
    info["missing_months"] = ym(missing[:12])
    needed = spec.get("min_coverage", 0.8)
    if ratio < needed:
        raise InputProblem(f"covers only {ratio:.0%} of the {label}; needs {needed:.0%}")
    if len(missing):
        info["warnings"].append(
            f"{len(missing)} of {len(expected)} {label} not covered, e.g. {ym(missing[:3])}")


def validate_weather(raw, spec, ctx, info):
    df = require_columns(raw, spec["columns"], ["month", "temp_c"], extra=["climate_source"])
    df["month"] = parse_months(df["month"])
    check_duplicates(df["month"], "months")
    low, high = spec.get("plausible_range_c", [-10, 55])
    df["temp_c"] = parse_numbers(df["temp_c"], "temp_c", low, high)
    if df["temp_c"].isna().any():
        info["warnings"].append(f"{int(df['temp_c'].isna().sum())} empty temperature value(s)")
    if df["climate_source"].isna().all():
        info["warnings"].append("no climate_source values: provenance unknown")
    df = df.sort_values("month").reset_index(drop=True)
    check_coverage(df["month"], ctx["months"], spec, info, "demand months")
    by = df.set_index("month")["temp_c"]
    summer = by[by.index.month.isin([7, 8])].mean()
    winter = by[by.index.month.isin([1, 2])].mean()
    info["summary"].update(mean_c=rnd(by.mean()), july_august_c=rnd(summer),
                           january_february_c=rnd(winter))
    if pd.notna(summer) and pd.notna(winter) and summer <= winter:
        info["warnings"].append(
            "July-August is not warmer than January-February: wrong column, "
            "hemisphere or a month shift?")
    return df


def validate_macro(raw, spec, ctx, info):
    df = require_columns(raw, spec["columns"], ["year", "gdp_real", "population"],
                         extra=["source_id", "publication_date"])
    year = pd.to_numeric(df["year"], errors="coerce")
    if year.isna().any() or (year % 1 != 0).any() or ((year < 1900) | (year > 2100)).any():
        raise InputProblem("'year' must contain whole years between 1900 and 2100")
    df["year"] = year.astype(int)
    check_duplicates(df["year"], "years")
    df["gdp_real"] = parse_numbers(df["gdp_real"], "gdp_real", 1e-9, 1e18)
    df["population"] = parse_numbers(df["population"], "population", 1e-9, 1e12)
    df = df.sort_values("year").reset_index(drop=True)

    limit = spec.get("max_yearly_change", 0.25)
    jumps = df.loc[df["gdp_real"].pct_change().abs() > limit, "year"].tolist()
    if jumps:
        info["warnings"].append(f"GDP changes by more than {limit:.0%} in {jumps}: "
                                "possible unit, currency or base-year change")
    repeated = df.loc[df["gdp_real"].eq(df["gdp_real"].shift()), "year"].tolist()
    if repeated:
        info["warnings"].append(f"GDP equals the previous year's in {repeated}: "
                                "possible carried-forward value")
    if df["publication_date"].isna().all():
        info["warnings"].append("no publication_date: look-ahead cannot be checked in forecasts")
    else:
        published = pd.to_datetime(df["publication_date"], errors="coerce")
        if (df["publication_date"].notna() & published.isna()).any():
            info["warnings"].append("some publication_date values cannot be parsed")
        year_end = pd.to_datetime(df["year"].astype(str) + "-12-31")
        early = df.loc[published.notna() & (published < year_end), "year"].tolist()
        if early:
            info["warnings"].append(
                f"publication_date is before the end of the year it describes: {early}")

    demand_years = sorted(set(ctx["months"].year))
    overlap = sorted(set(df["year"]) & set(demand_years))
    if not overlap:
        raise InputProblem("no year overlaps the demand series")
    info["summary"].update(first_year=int(df["year"].min()), last_year=int(df["year"].max()),
                           years_overlapping_demand=len(overlap))
    needed = spec.get("min_years", 10)
    if len(overlap) < needed:
        info["warnings"].append(f"only {len(overlap)} overlapping year(s), below "
                                f"min_years={needed}: module 09 stays descriptive")
    absent = [y for y in demand_years if y not in set(df["year"])]
    if absent:
        info["warnings"].append(f"demand years without macro data: {absent}")
    return df


def validate_peak(raw, spec, ctx, info):
    df = require_columns(raw, spec["columns"], ["timestamp", "peak_mw"], extra=["source_id"])
    stamps = pd.to_datetime(df["timestamp"], errors="coerce")
    if stamps.isna().any():
        raise InputProblem(f"{int(stamps.isna().sum())} missing or unparseable timestamp(s)")
    df["timestamp"] = stamps
    check_duplicates(df["timestamp"], "timestamps")
    low, high = spec.get("plausible_range_mw", [200, 10000])
    df["peak_mw"] = parse_numbers(df["peak_mw"], "peak_mw", low, high)
    df = df.sort_values("timestamp").reset_index(drop=True)

    step = df["timestamp"].diff().dropna().median() if len(df) > 1 else pd.NaT
    if pd.isna(step):
        cadence = "unknown"
    elif step <= pd.Timedelta(hours=1):
        cadence = "hourly or finer"
    elif pd.Timedelta(hours=20) <= step <= pd.Timedelta(hours=28):
        cadence = "daily"
    else:
        cadence = "irregular"
    info["summary"]["cadence"] = cadence
    if cadence != "hourly or finer":
        info["warnings"].append(
            f"cadence is {cadence}: load factor and ramp rates need hourly data")

    month = df["timestamp"].dt.to_period("M").dt.to_timestamp()
    check_coverage(pd.DatetimeIndex(month.unique()), ctx["months"], spec, info, "demand months")
    monthly_max = df.groupby(month)["peak_mw"].max()
    demand = ctx["demand"].reindex(monthly_max.index)
    average_mw = demand * 1000 / (monthly_max.index.days_in_month * 24)
    below = int((monthly_max < average_mw).sum())
    if below:
        info["warnings"].append(
            f"in {below} month(s) the peak is below the average load implied by the "
            "demand series: check the unit or the definition")
    return df


def validate_production(raw, spec, ctx, info):
    df = require_columns(raw, spec["columns"], ["month", "value"])
    df["month"] = parse_months(df["month"])
    check_duplicates(df["month"], "months")
    low, high = spec.get("plausible_range_gwh", [400, 3500])
    df["production_gwh"] = parse_numbers(df.pop("value"), "production_gwh", low, high)
    df = df.sort_values("month").reset_index(drop=True)
    check_coverage(df["month"], ctx["months"], spec, info, "demand months")
    df["demand_gwh"] = df["month"].map(ctx["demand"])
    df["production_minus_demand_gwh"] = df["production_gwh"] - df["demand_gwh"]
    df["ratio"] = df["production_gwh"] / df["demand_gwh"]
    mean_ratio = df["ratio"].mean()
    info["summary"].update(mean_ratio=rnd(mean_ratio, 3), min_ratio=rnd(df["ratio"].min(), 3),
                           max_ratio=rnd(df["ratio"].max(), 3))
    low_r, high_r = spec.get("ratio_range", [0.8, 1.5])
    if pd.notna(mean_ratio) and not low_r <= mean_ratio <= high_r:
        info["warnings"].append(
            f"mean production/consumption ratio {mean_ratio:.2f} is outside "
            f"[{low_r}, {high_r}]: different definition or unit?")
    return df


def validate_covid(raw, spec, ctx, info):
    df = require_columns(raw, spec["columns"], ["month", "stringency"])
    df["month"] = parse_months(df["month"])
    check_duplicates(df["month"], "months")
    df["stringency"] = parse_numbers(df["stringency"], "stringency", 0, 100)
    df = df.sort_values("month").reset_index(drop=True)
    check_coverage(df["month"], ctx["covid_months"], spec, info, "COVID-window months")
    return df


VALIDATORS = {"weather_monthly": validate_weather, "macro_annual": validate_macro,
              "peak_hourly": validate_peak, "production_context": validate_production,
              "covid_stringency": validate_covid}


def validate_additional_inputs(cfg, root, df, run_dir, snapshot_dir, rep):
    section = cfg.get("additional_inputs")
    if section is None and "optional_inputs" in cfg:
        section = cfg["optional_inputs"]
        rep["warnings"].append("config key 'optional_inputs' is the old name: "
                               "rename it to 'additional_inputs'")
    if not section:
        rep["warnings"].append("config has no 'additional_inputs' section")
        return {}
    ctx = dict(months=df.index, demand=df["value_gwh"],
               covid_months=df.index[df["in_covid_window"]])
    results = {}
    for name, spec in section.items():
        info = dict(status="PARTIAL", reason="additional input not provided (enabled: false)",
                    errors=[], warnings=[], summary={})
        if name not in VALIDATORS:
            info.update(status="FAILED", reason=None)
            info["errors"].append("unknown additional input: no validator exists for it")
        elif spec.get("enabled", False):
            info.update(status="FAILED", reason=None)
            try:
                path = resolve(root, spec["path"])
                raw, _ = read_input(path)
                snapshot = make_snapshot(path, snapshot_dir)
                clean = VALIDATORS[name](raw, spec, ctx, info)
                out = run_dir / "features" / f"validated_{name}.csv"
                clean.to_csv(out, index=False)
                info.update(status="SUCCEEDED", rows=int(len(raw)), sha256=snapshot["sha256"],
                            output=str(out))
            except (InputProblem, StageFailure, KeyError) as exc:
                info["errors"].append(f"missing config key {exc}" if isinstance(exc, KeyError)
                                      else str(exc))
        results[name] = info
        for text in info["warnings"]:
            rep["warnings"].append(f"{name}: {text}")
        if info["status"] == "FAILED":
            rep["errors"].append(f"additional input '{name}': " + "; ".join(info["errors"]))
    return results


# ---- main -------------------------------------------------------------------
def print_summary(rep, paths):
    line = "=" * 70
    print(f"\n{line}\nSTAGE 01 - {rep['status']}\n{line}")
    if rep.get("first_month"):
        print(f"Series: {rep['first_month']} to {rep['last_month']} | "
              f"{rep['months_in_file']} rows | {rep['months_usable']} usable months")
        print(f"Policy counts: {rep['policy_counts']}")
        if rep["masked_months"]:
            print(f"Masked months: {list(rep['masked_months'])}")
        if rep["flagged_months"]:
            print(f"Flagged months: {list(rep['flagged_months'])}")
        ap = rep["annual_profiles"]
        print(f"Annual profiles: {ap['n_eligible']} eligible "
              f"(need {ap['min_profiles_to_cluster']}): {ap['eligible_years']}")
    if rep.get("additional_inputs"):
        print("\nAdditional inputs:")
        for name, info in rep["additional_inputs"].items():
            detail = info["reason"] or (f"{info.get('rows')} rows, coverage {info.get('coverage', 'n/a')}"
                                        if info["status"] == "SUCCEEDED" else "; ".join(info["errors"]))
            print(f"  {name}: {info['status']} - {detail}")
    for kind in ("errors", "warnings"):
        if rep[kind]:
            print(f"\n{kind.upper()}:")
            for item in rep[kind]:
                print(f"  - {item}")
    if paths:
        print("\nOutputs:")
        for p in paths:
            print(f"  {p}")


def run(config_path, run_id=None):
    started = now_utc()
    rep = {"stage": STAGE, "status": "FAILED", "errors": [], "warnings": []}
    try:
        cfg, root, cfg_path = load_config(config_path)
    except StageFailure as exc:
        print(f"[FAILED] {exc}", file=sys.stderr)
        return 1

    run_id = run_id or "behavior_" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_root = resolve(root, cfg["run"]["output_root"])
    run_dir = out_root / run_id
    for sub in cfg["run"].get("subfolders", ["features", "metrics"]):
        (run_dir / sub).mkdir(parents=True, exist_ok=True)
    shutil.copy2(cfg_path, run_dir / "config_used.yaml")

    input_path = resolve(root, cfg["dataset"]["path"])
    snapshot, dataset_version, outputs, df = None, "unknown", [], None
    try:
        raw, encoding = read_input(input_path)
        rep["input_file"], rep["input_encoding"] = str(input_path), encoding
        snapshot = make_snapshot(input_path, out_root / cfg["run"].get("snapshot_dir", "snapshots"))
        dataset_version = os.environ.get("TEIP_DATASET_VERSION") or cfg["run"].get(
            "dataset_version", "unversioned")
        if dataset_version == "unversioned":
            dataset_version = "sha256-" + snapshot["sha256"][:12]

        df = standardize(raw, cfg["dataset"]["columns"], rep)
        df = validate_series(df, cfg, rep)
        df = to_regular_index(df, cfg, rep)
        df = apply_quality_policy(df, cfg, rep)
        df = summarize(df, cfg, rep)

        outputs.append(write_outputs(df, cfg, rep, run_dir))
        snapshot_dir = out_root / cfg["run"].get("snapshot_dir", "snapshots")
        rep["additional_inputs"] = validate_additional_inputs(
            cfg, root, df, run_dir, snapshot_dir, rep)
        outputs += [Path(i["output"]) for i in rep["additional_inputs"].values()
                    if i.get("output")]
        if rep["errors"]:
            rep["status"] = "FAILED"
        else:
            rep["status"] = "PARTIAL" if (rep["gap_months"] or rep["empty_values"]) else "SUCCEEDED"
    except StageFailure as exc:
        if str(exc):
            rep["errors"].append(str(exc))
        rep["status"] = "FAILED"

    rep.update(run_id=run_id, dataset_version=dataset_version, source_id=cfg["dataset"]["source_id"],
               concept=cfg["dataset"]["concept"], started_at=started, finished_at=now_utc())
    metrics_path = run_dir / "metrics" / "ingest_validate.json"
    metrics_path.write_text(json.dumps(rep, indent=2, default=json_default), encoding="utf-8")
    outputs.append(metrics_path)

    config_sha = sha256_file(cfg_path)
    entry = dict(status=rep["status"], started_at=started, finished_at=rep["finished_at"],
                 warnings=rep["warnings"], errors=rep["errors"],
                 additional_inputs={n: {k: i.get(k) for k in ("status", "reason", "sha256", "output")}
                                    for n, i in rep.get("additional_inputs", {}).items()},
                 outputs=[str(p) for p in outputs])
    outputs.append(write_manifest(run_dir, cfg, run_id, dataset_version, snapshot, config_sha, entry))
    print_summary(rep, outputs)
    return 0 if rep["status"] != "FAILED" else 1


def main():
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description="Stage 01: ingest and validate the monthly series")
    ap.add_argument("--config", default=str(here / "config.yaml"), help="path to config.yaml")
    ap.add_argument("--run-id", default=None, help="reuse a run folder (stages share one run_id)")
    args = ap.parse_args()
    sys.exit(run(args.config, args.run_id))


if __name__ == "__main__":
    main()