#!/usr/bin/env python3
"""
Robust STL Anomaly Detector - Flexible Pipeline

This script applies robust STL decomposition to detect anomalies in time series data.
Supports multiple data sources:
  - DEMAND: Tunisia monthly electricity demand (OOS + Ember backfill, 2020-2026)
  - PRODUCTION: Monthly electricity production by fuel type (2005-2024)

What this script does
  1. Reads monthly time series data (configurable source)
  2. Fits a robust STL (period 12) on the series: NO external events/covariates
  3. Applies the SHARED rule to the STL residual:
         z = 0.6745 * (residual - median) / MAD
         strong alert if |z| > 3, medium alert if |z| > 2
  4. Writes detector_stl.csv, detection_performance_stl.csv, run_info_stl.json, stl_plot.png

Input  : Configurable CSV file (see CFG)
Output : output/ folder next to this script

Requires: pandas, numpy, statsmodels, matplotlib
"""
import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from statsmodels.tsa.seasonal import STL

ROOT = Path(__file__).resolve().parents[3]  # repository root

# ---- CONFIG -----------------------------------------------------------------
# Configuration profiles for different data sources
CONFIG_PROFILES = {
    "demand": {
        # Tunisia electricity demand (OOS + Ember backfill)
        "oos_file": ROOT / "scripts/modele_M1/oos_residuals_tunisia.csv",
        "master_file": ROOT / "scripts/modele_M1/master_monthly_tunisia.csv",
        "ember_file": ROOT / "data/sarra/teip-data/data/clean/demand_monthly_countries.csv",
        "country": "TUN",
        "col_month": "month",
        "col_actual": "actual_gwh",
        "col_master_actual": "demand_gwh",
        "detector": "stl_robust_demand",
        "data_type": "demand",
    },
    "production": {
        # Nearby countries electricity production
        "production_file": ROOT / "data/salim/nearby_countries_scraped_raw/data/productionmensuelledelectricitepartypedecombustible.csv",
        "col_date": "Date",
        "col_production": "Production totale . en GWh",
        "detector": "stl_robust_production",
        "data_type": "production",
    }
}

# Default configuration (demand)
CFG: dict[str, Any] = {
    **CONFIG_PROFILES["demand"],
    "out_dir": Path(__file__).resolve().parent / "output",
    "period": 12, "seasonal": 13, "robust": True, "min_months": 24,
    "inner_iter": 2, "outer_iter": 1,
    "z_const": 0.6745, "z_medium": 2.0, "z_strong": 3.0,
    "dataset_version": os.environ.get("TEIP_DATASET_VERSION", "unversioned"),
    "provisional_from": "2025-01",
    "covid_window": ("2020-03", "2020-06"),
    "eval_magnitudes": (0.05, 0.10, 0.20), "eval_draws": 100,
    "eval_share": 0.08, "eval_seed": 42,
    "eval_exclude": ("2020-03", "2020-06"),
}


# ---- SHARED RULE ------------------------------------------------------------
def robust_z(resid: pd.Series, cfg: dict) -> pd.Series:
    """z = 0.6745 * (r - median) / MAD, with MAD = median(|r - median|)."""
    med = resid.median()
    mad = (resid - med).abs().median()
    if not np.isfinite(mad) or mad == 0:
        raise ValueError("MAD of the STL residual is zero: robust z-score undefined")
    return cfg["z_const"] * (resid - med) / mad


def alert_levels(z: pd.Series, cfg: dict) -> pd.Series:
    a = z.abs()
    return pd.Series(
        np.select([a > cfg["z_strong"], a > cfg["z_medium"]], ["strong", "medium"],
                  default="none"),
        index=z.index)




# ---- LOAD -------------------------------------------------------------------
def parse_french_date(date_str: str) -> pd.Timestamp:
    """Parse French month format: 'janvier-05', 'janv-24', '1 / 2005', etc."""
    months_full = {
        "janvier": 1, "février": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6,
        "juillet": 7, "août": 8, "septembre": 9, "octobre": 10, "novembre": 11,
        "décembre": 12
    }
    months_abbr = {
        "janv": 1, "févr": 2, "mars": 3, "avr": 4, "mai": 5, "juin": 6,
        "juil": 7, "août": 8, "sept": 9, "oct": 10, "nov": 11, "déc": 12
    }
    
    date_str = date_str.strip().lower()
    
    # Format: "1 / 2005"
    if " / " in date_str:
        parts = date_str.split(" / ")
        month = int(parts[0])
        year = int(parts[1])
        return pd.Timestamp(year=year, month=month, day=1)
    
    # Format: "janvier-05", "janv-24", etc.
    if "-" in date_str:
        parts = date_str.split("-")
        month_name = parts[0].strip()
        year_str = parts[1].strip()
        
        # Try abbreviated form first
        if month_name in months_abbr:
            month = months_abbr[month_name]
        elif month_name in months_full:
            month = months_full[month_name]
        else:
            raise ValueError(f"Unknown month: {month_name}")
        
        year = int(year_str)
        if year < 100:
            year = 2000 + year if year < 50 else 1900 + year
        return pd.Timestamp(year=year, month=month, day=1)
    
    raise ValueError(f"Cannot parse date: {date_str}")


def load_production(cfg: dict[str, Any]) -> pd.Series:
    """Load monthly total electricity production."""
    path = Path(cfg["production_file"])
    if not path.exists():
        raise FileNotFoundError(f"Production file not found: {path}")
    
    # Try different encodings
    encodings = ["utf-8", "latin-1", "iso-8859-1", "cp1252"]
    df = None
    for encoding in encodings:
        try:
            df = pd.read_csv(path, delimiter=";", encoding=encoding)
            break
        except (UnicodeDecodeError, LookupError):
            continue
    
    if df is None:
        raise ValueError(f"Could not read production file with encodings: {encodings}")
    
    if cfg["col_date"] not in df.columns or cfg["col_production"] not in df.columns:
        raise ValueError(f"Missing columns. Found: {list(df.columns)}")
    
    dates = pd.to_datetime(df[cfg["col_date"]].apply(parse_french_date))
    production = pd.to_numeric(df[cfg["col_production"]], errors="coerce")
    
    valid_idx = production.notna()
    dates = dates[valid_idx]
    production = production[valid_idx]
    
    if dates.duplicated().any():
        raise ValueError("Duplicate dates found in production data")
    
    s = pd.Series(production.values, index=dates).sort_index()
    
    if (s <= 0).any():
        raise ValueError("Non-positive production values found (invalid data)")
    
    return s

def load_actual(cfg: dict[str, Any]) -> tuple[pd.Series, str, str]:
    """Return (monthly series with NaN for gaps, source label, M1 run_id).
    
    Merges OOS + Ember data for extended historical coverage:
    - 2023-2026: Use OOS (M1 forecasts) if available
    - 2020-2022: Backfill with Ember monthly demand (converted GWh/day → GWh/month)
    """
    series_parts = {}
    src_run = ""
    
    # 1. Try OOS first (2023 onwards, typically)
    oos_path = Path(cfg["oos_file"])
    if oos_path.exists():
        df = pd.read_csv(oos_path)
        missing = [c for c in (cfg["col_month"], cfg["col_actual"]) if c not in df.columns]
        if missing:
            raise ValueError(f"{oos_path.name}: missing column(s) {missing}")
        month = pd.to_datetime(df[cfg["col_month"]]).dt.to_period("M").dt.to_timestamp()
        if month.duplicated().any():
            raise ValueError(f"{oos_path.name}: duplicated months")
        values = pd.to_numeric(df[cfg["col_actual"]], errors="coerce")
        if (values.dropna() <= 0).any():
            raise ValueError(f"{oos_path.name}: non-positive demand values (invalid data)")
        series_parts["oos"] = pd.Series(values.values, index=month).sort_index()
        src_run = (str(df["run_id"].dropna().iloc[-1])
                   if "run_id" in df.columns and df["run_id"].notna().any() else "")
    
    # 2. Try Ember monthly as backfill (covers 2020 onwards)
    ember_path = Path(cfg["ember_file"])
    if ember_path.exists():
        df = pd.read_csv(ember_path)
        # Filter for Tunisia and electricity_demand_gwh_per_day indicator
        df_tun = df[(df["country"] == cfg["country"]) &
                    (df["indicator"] == "electricity_demand_gwh_per_day")].copy()
        if not df_tun.empty:
            month_dt = pd.to_datetime(df_tun["month"])
            month = month_dt.dt.to_period("M").dt.to_timestamp()
            # Convert GWh/day to monthly GWh by multiplying by days in month
            days_in_month = month_dt.dt.daysinmonth.values
            values = (pd.to_numeric(df_tun["value"].values, errors="coerce") * days_in_month)
            values_series = pd.Series(values)
            if (values_series.dropna() <= 0).any():
                raise ValueError(f"{ember_path.name}: non-positive demand values (invalid data)")
            if month.duplicated().any():
                raise ValueError(f"{ember_path.name}: duplicated months for {cfg['country']}")
            series_parts["ember"] = pd.Series(values, index=month).sort_index()
    
    # 3. Merge: OOS takes priority where present, Ember fills 2020-2022 gap
    if "oos" in series_parts and "ember" in series_parts:
        oos_s = series_parts["oos"]
        ember_s = series_parts["ember"]
        # Combine: keep OOS where present, use Ember for dates before OOS starts
        merged = ember_s.copy()
        merged[oos_s.index] = oos_s   # OOS overwrites Ember in 2023+
        return merged, f"ember_backfill+oos ({ember_s.index.min().strftime('%Y-%m')} → {merged.index.max().strftime('%Y-%m')})", src_run
    elif "oos" in series_parts:
        return series_parts["oos"], "oos_residuals_tunisia", src_run
    elif "ember" in series_parts:
        s = series_parts["ember"]
        return s, f"ember_monthly_demand ({s.index.min().strftime('%Y-%m')} → {s.index.max().strftime('%Y-%m')})", ""
    
    raise FileNotFoundError(
        f"none of {oos_path}, {ember_path} found or loaded")


# ---- ROBUST STL -------------------------------------------------------------
def fit_stl(s: pd.Series, cfg: dict):
    """Robust STL on the span of valid values. Interior gaps are interpolated
    ONLY to let STL run; they are never published (no row) and set status PARTIAL."""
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


def strength(rem: pd.Series, comp: pd.Series) -> float:
    """Wang, Smith & Hyndman (2006), in [0, 1]."""
    return float(max(0.0, 1 - rem.var() / (rem + comp).var()))


# ---- EVALUATION BY INJECTED ANOMALIES (M2 step 8) ---------------------------
def evaluate(s: pd.Series, cfg: dict, meta: dict) -> pd.DataFrame:
    rng = np.random.default_rng(cfg["eval_seed"])
    valid = s.dropna()
    lo, hi = (pd.Timestamp(x) for x in cfg["eval_exclude"])
    pool = [m for m in valid.index if not (lo <= m <= hi)]
    k = max(1, round(cfg["eval_share"] * len(pool)))
    thresholds = {"medium_or_strong": cfg["z_medium"], "strong": cfg["z_strong"]}
    rows = []
    for mag in cfg["eval_magnitudes"]:
        counts = {name: dict(tp=0, fp=0, fn=0, tn=0) for name in thresholds}
        for _ in range(cfg["eval_draws"]):
            inj = set(rng.choice(np.array(pool, dtype="datetime64[ns]"), k, replace=False))
            inj = {pd.Timestamp(x) for x in inj}
            x = s.copy()
            x.loc[list(inj)] *= (1 + mag)
            res, _ = fit_stl(x, cfg)
            rem = res.loc[res["observed"].notna(), "remainder"]
            z = robust_z(rem, cfg).abs().reindex(pool)
            truth = pd.Series([m in inj for m in pool], index=pool)
            for name, thr in thresholds.items():
                flag = z > thr
                c = counts[name]
                c["tp"] += int((flag & truth).sum()); c["fp"] += int((flag & ~truth).sum())
                c["fn"] += int((~flag & truth).sum()); c["tn"] += int((~flag & ~truth).sum())
        for name, c in counts.items():
            p = c["tp"] / (c["tp"] + c["fp"]) if (c["tp"] + c["fp"]) else np.nan
            r = c["tp"] / (c["tp"] + c["fn"]) if (c["tp"] + c["fn"]) else np.nan
            f1 = 2 * p * r / (p + r) if (p == p and r == r and (p + r) > 0) else np.nan
            far = c["fp"] / (c["fp"] + c["tn"]) if (c["fp"] + c["tn"]) else np.nan
            rows.append(dict(detector=cfg["detector"], magnitude_pct=int(round(mag * 100)),
                             alert_rule=name, threshold=thresholds[name],
                             n_draws=cfg["eval_draws"], n_injected_per_draw=k,
                             precision=p, recall=r, f1=f1, false_alert_rate=far, **meta))
    return pd.DataFrame(rows)


# ---- PLOT -------------------------------------------------------------------
def plot(res: pd.DataFrame, levels: pd.Series, path: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(4, 1, figsize=(9, 8), sharex=True)
    for ax, col in zip(axes, ["observed", "trend", "seasonal", "remainder"]):
        ax.plot(res.index, res[col], lw=1)
        ax.set_ylabel(col)
    for lvl, color in (("medium", "orange"), ("strong", "red")):
        idx = levels.index[levels == lvl]
        axes[-1].scatter(idx, res.loc[idx, "remainder"], s=18, color=color,
                         zorder=3, label=f"{lvl} alert")
    axes[-1].legend(loc="upper left")
    fig.suptitle("Robust STL - Tunisia monthly demand (GWh)")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---- MAIN -------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Robust STL Anomaly Detector")
    ap.add_argument("--data-source", choices=["demand", "production"], default="demand",
                    help="Data source to analyze (demand: Tunisia demand 2020-2026, production: 2005-2024)")
    ap.add_argument("--oos", type=Path, help="OOS residuals file (demand only)")
    ap.add_argument("--master", type=Path, help="Master file (demand only)")
    ap.add_argument("--production-file", type=Path, help="Production file (production only)")
    ap.add_argument("--out-dir", type=Path, help="Output directory")
    ap.add_argument("--dataset-version", help="Dataset version")
    ap.add_argument("--no-eval", action="store_true", help="skip the injected-anomaly evaluation")
    a = ap.parse_args()

    # Load configuration profile
    cfg = dict(CFG)
    profile = CONFIG_PROFILES.get(a.data_source, CONFIG_PROFILES["demand"])
    cfg.update(profile)
    
    # Override with command-line arguments
    if a.oos:
        cfg["oos_file"] = a.oos
    if a.master:
        cfg["master_file"] = a.master
    if a.production_file:
        cfg["production_file"] = a.production_file
    if a.out_dir:
        cfg["out_dir"] = a.out_dir
    if a.dataset_version:
        cfg["dataset_version"] = a.dataset_version
    
    out = Path(cfg["out_dir"]); out.mkdir(parents=True, exist_ok=True)
    run_id = "stl_" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    model_version = (f"stl_robust_p{cfg['period']}_s{cfg['seasonal']}"
                    f"_o{cfg['outer_iter']}_v1")
    meta = dict(run_id=run_id, dataset_version=cfg["dataset_version"],
                model_version=model_version)
    info: dict[str, Any] = dict(meta, status="FAILED", message="", detector=cfg["detector"])

    try:
        # Load data based on source
        if a.data_source == "production":
            s = load_production(cfg)
            source = "production_monthly"
            source_run = ""
        else:
            s, source, source_run = load_actual(cfg)
        
        res, n_gaps = fit_stl(s, cfg)
        obs = res[res["observed"].notna()]
        z = robust_z(obs["remainder"], cfg)
        levels = alert_levels(z, cfg)
        status = "PARTIAL" if n_gaps else "SUCCEEDED"
        meta["status"] = status

        expected = obs["trend"] + obs["seasonal"]
        
        # Build table with data source-specific columns
        table_dict = {
            "month": obs.index.to_series().dt.strftime("%Y-%m").values,
            "detector": cfg["detector"],
            "actual_gwh": obs["observed"].values,
            "expected_stl_gwh": expected.values,
            "trend_gwh": obs["trend"].values, "seasonal_gwh": obs["seasonal"].values,
            "residual_gwh": obs["remainder"].values,
            "residual_pct": (100 * obs["remainder"] / expected).values,
            "z_robust": z.values, "alert_level": levels.values,
            "alert_stl": (levels != "none").values,
            "direction": np.where(obs["remainder"] >= 0, "positive", "negative"),
            "source_run_id": source_run, **meta}
        
        # Add country for demand data
        if a.data_source == "demand":
            table_dict["country"] = cfg.get("country", "TUN")
            table_dict["is_provisional"] = (obs.index >= pd.Timestamp(cfg["provisional_from"]))
        
        table_columns = ["month", "detector", "actual_gwh", "expected_stl_gwh", "trend_gwh",
                        "seasonal_gwh", "residual_gwh", "residual_pct", "z_robust", "alert_level",
                        "alert_stl", "direction", "source_run_id", "run_id", "dataset_version", "model_version", "status"]
        if a.data_source == "demand":
            table_columns.insert(1, "country")
            table_columns.insert(11, "is_provisional")
        
        table = pd.DataFrame(table_dict)[table_columns]
        table.round(4).to_csv(out / "detector_stl.csv", index=False)
        plot(res, levels[levels != "none"], out / "stl_plot.png")

        lo, hi = (pd.Timestamp(x) for x in cfg["covid_window"])
        flagged_covid = [m.strftime("%Y-%m") for m in levels.index
                         if lo <= m <= hi and levels[m] != "none"]
        info.update(
            status=status, input_source=source, source_run_id=source_run,
            n_months=int(len(obs)), first_month=str(obs.index.min().strftime("%Y-%m")),
            last_month=str(obs.index.max().strftime("%Y-%m")),
            n_gap_months_interpolated_for_fit_only=int(n_gaps),
            trend_strength=float(round(strength(obs["remainder"], obs["trend"]), 3)),
            seasonal_strength=float(round(strength(obs["remainder"], obs["seasonal"]), 3)),
            alerts=dict({k: int((levels == k).sum()) for k in ("strong", "medium", "none")}),
            covid_window=list(cfg["covid_window"]),
            covid_lockdown_detected=bool(flagged_covid), covid_months_flagged=list(flagged_covid),
            rule=dict(z="0.6745*(r-median)/MAD", medium=float(cfg["z_medium"]), strong=float(cfg["z_strong"])),
            stl=dict(period=int(cfg["period"]), seasonal=int(cfg["seasonal"]), robust=bool(cfg["robust"]),
                     inner_iter=int(cfg["inner_iter"]), outer_iter=int(cfg["outer_iter"])))

        if not a.no_eval:
            perf = evaluate(s, cfg, dict(run_id=run_id, dataset_version=cfg["dataset_version"],
                                         model_version=model_version, status=status))
            perf.round(4).to_csv(out / "detection_performance_stl.csv", index=False)

        print(f"[{status}] {run_id} | {source} | {len(obs)} months "
              f"{info['first_month']} -> {info['last_month']}")
        print("alerts:", info["alerts"], "| covid detected:", info["covid_lockdown_detected"])
    except Exception as e:                                   # status FAILED
        info.update(status="FAILED", message=f"{type(e).__name__}: {e}")
        table_columns = ["month", "detector", "actual_gwh", "expected_stl_gwh", "trend_gwh",
                        "seasonal_gwh", "residual_gwh", "residual_pct", "z_robust", "alert_level",
                        "alert_stl", "direction", "source_run_id", "run_id", "dataset_version", "model_version", "status"]
        pd.DataFrame(columns=table_columns).to_csv(out / "detector_stl.csv", index=False)
        print("[FAILED]", info["message"], file=sys.stderr)
        (out / "run_info_stl.json").write_text(json.dumps(info, indent=2))
        sys.exit(1)

    (out / "run_info_stl.json").write_text(json.dumps(info, indent=2))


if __name__ == "__main__":
    main()
