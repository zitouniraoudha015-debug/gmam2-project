#!/usr/bin/env python3

"""

TEIP - M2 anomaly detection - DECOMPOSITION DETECTOR (robust STL)



Spec (M2, step 3): "Detecteur par decomposition : STL robuste, meme regle sur

son residu."  This is detector 2 of the 3 voters (statistical, decomposition,

Isolation Forest). The vote (>= 2 detectors out of 3) is done elsewhere.



What this script does

  1. Reads the monthly actual demand (actual_gwh) of Tunisia.

  2. Fits a robust STL (period 12) on the series alone: NO event variable,

     no Ramadan, no covid index (the detector must not know the events,

     otherwise it absorbs them; events only label anomalies afterwards).

  3. Applies the SHARED rule to the STL residual:

         z = 0.6745 * (residual - median) / MAD

         strong alert if |z| > 3, medium alert if |z| > 2

  4. Writes detector_stl.csv (+ detection_performance_stl.csv, run_info_stl.json,

     stl_plot.png) with run_id, dataset_version, model_version and status.



Input  : oos_residuals_tunisia.csv (column actual_gwh). While M1 is not ready,

         falls back to master_monthly_tunisia.csv (column demand_gwh).

         STL does not use any forecast, so there is no in-sample forecast issue.

Output : output/ folder next to this script.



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



# Default paths are independent of the working directory and script location.
TEIP_ROOT = Path(r"C:\Users\Adam\Desktop\TEIP")
M2_INPUT = TEIP_ROOT / "data" / "models_input" / "m2"
M1_OUTPUT = TEIP_ROOT / "data" / "models_output" / "m1"
M2_OUTPUT = TEIP_ROOT / "data" / "models_output" / "m2"

CFG: dict[str, Any] = dict(
    oos_file=M1_OUTPUT / "oos_residuals_tunisia.csv",
    master_file=M2_INPUT / "master_monthly_tunisia.csv",
    ember_file=M2_INPUT / "demand_monthly_countries.csv",
    out_dir=M2_OUTPUT,
    country="TUN",
    col_month="month",
    col_actual="actual_gwh",
    col_master_actual="demand_gwh",
    period=12,
    seasonal=13,
    robust=True,
    min_months=24,
    inner_iter=2,
    outer_iter=1,
    z_const=0.6745,
    z_medium=2.0,
    z_strong=3.0,
    detector="stl_robust",
    dataset_version=os.environ.get("TEIP_DATASET_VERSION", "unversioned"),
    provisional_from="2025-01",
    covid_window=("2020-03", "2020-06"),
    eval_magnitudes=(0.05, 0.10, 0.20),
    eval_draws=100,
    eval_share=0.08,
    eval_seed=42,
    eval_exclude=("2020-03", "2020-06"),
)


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

def _read_monthly(path: Path, value_column: str) -> pd.Series:
    df = pd.read_csv(path)
    required = {"month", value_column}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"{path.name}: missing columns {sorted(missing)}")
    dates = pd.to_datetime(df["month"], errors="coerce")
    if dates.isna().any():
        raise ValueError(f"{path.name}: invalid monthly dates")
    idx = dates.dt.to_period("M").dt.to_timestamp()
    if idx.duplicated().any():
        raise ValueError(f"{path.name}: duplicate months")
    values = pd.to_numeric(df[value_column], errors="coerce")
    if values.isna().any() or (values <= 0).any():
        raise ValueError(f"{path.name}: missing or invalid demand values")
    return pd.Series(values.to_numpy(dtype=float), index=idx).sort_index()


def load_actual(cfg: dict[str, Any]) -> tuple[pd.Series, str, str]:
    """Prefer M1 actual observations, use master or Ember as historical backfill.

    Missing source files are skipped; malformed existing files raise an error.
    All sources must represent monthly total GWh.
    """
    parts: list[tuple[str, pd.Series]] = []
    src_run = ""
    ember_path = Path(cfg["ember_file"])
    master_path = Path(cfg["master_file"])
    oos_path = Path(cfg["oos_file"])

    if ember_path.exists():
        df = pd.read_csv(ember_path)
        needed = {"country", "indicator", "month", "value"}
        if needed - set(df.columns):
            raise ValueError(f"{ember_path.name}: missing columns {sorted(needed - set(df.columns))}")
        filtered = df.loc[
            (df["country"] == cfg["country"])
            & (df["indicator"] == "electricity_demand_gwh_per_day")
        ].copy()
        if not filtered.empty:
            filtered["value"] = pd.to_numeric(filtered["value"], errors="coerce")
            filtered["month"] = pd.to_datetime(filtered["month"], errors="coerce")
            if filtered["month"].isna().any() or filtered["value"].isna().any():
                raise ValueError(f"{ember_path.name}: invalid date or demand")
            filtered["total_gwh"] = filtered["value"] * filtered["month"].dt.daysinmonth
            idx = filtered["month"].dt.to_period("M").dt.to_timestamp()
            if idx.duplicated().any():
                raise ValueError(f"{ember_path.name}: duplicate TUN months")
            if (filtered["total_gwh"] <= 0).any():
                raise ValueError(f"{ember_path.name}: invalid demand")
            parts.append(("ember", pd.Series(filtered["total_gwh"].to_numpy(), index=idx).sort_index()))

    if master_path.exists():
        parts.append(("master", _read_monthly(master_path, cfg["col_master_actual"])))
    else:
        alternate = M2_INPUT / "master_monthly.csv"
        if alternate.exists():
            parts.append(("master", _read_monthly(alternate, cfg["col_master_actual"])))

    if oos_path.exists():
        parts.append(("oos", _read_monthly(oos_path, cfg["col_actual"])))
        df_meta = pd.read_csv(oos_path, usecols=lambda c: c == "run_id")
        if "run_id" in df_meta and df_meta["run_id"].notna().any():
            src_run = str(df_meta["run_id"].dropna().iloc[-1])

    if not parts:
        raise FileNotFoundError(
            "No monthly source found. Expected M1 oos_residuals_tunisia.csv or "
            "M2 master_monthly_tunisia.csv / master_monthly.csv / demand_monthly_countries.csv."
        )

    combined = parts[0][1].copy()
    labels = [parts[0][0]]
    for label, series in parts[1:]:
        combined = series.combine_first(combined)
        labels.append(label)
    return combined.sort_index(), "+".join(labels), src_run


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

TABLE_COLUMNS = [

    "month", "country", "detector", "actual_gwh", "expected_stl_gwh", "trend_gwh",

    "seasonal_gwh", "residual_gwh", "residual_pct", "z_robust", "alert_level",

    "alert_stl", "direction", "is_provisional", "source_run_id",

    "run_id", "dataset_version", "model_version", "status"]





def main():

    ap = argparse.ArgumentParser(description="TEIP M2 - robust STL detector")

    ap.add_argument("--oos", type=Path, default=CFG["oos_file"])

    ap.add_argument("--master", type=Path, default=CFG["master_file"])
    ap.add_argument("--ember", type=Path, default=CFG["ember_file"])

    ap.add_argument("--out-dir", type=Path, default=CFG["out_dir"])

    ap.add_argument("--dataset-version", default=CFG["dataset_version"])

    ap.add_argument("--no-eval", action="store_true", help="skip the injected-anomaly evaluation")

    a = ap.parse_args()



    cfg = dict(CFG, oos_file=a.oos, master_file=a.master, ember_file=a.ember, out_dir=a.out_dir,

               dataset_version=a.dataset_version)

    out = Path(cfg["out_dir"]); out.mkdir(parents=True, exist_ok=True)

    run_id = "stl_" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    model_version = (f"stl_robust_p{cfg['period']}_s{cfg['seasonal']}"

                    f"_o{cfg['outer_iter']}_v1")

    meta = dict(run_id=run_id, dataset_version=cfg["dataset_version"],

                model_version=model_version)

    info: dict[str, Any] = dict(meta, status="FAILED", message="", detector=cfg["detector"])



    try:

        s, source, source_run = load_actual(cfg)

        res, n_gaps = fit_stl(s, cfg)

        obs = res[res["observed"].notna()]

        z = robust_z(obs["remainder"], cfg)

        levels = alert_levels(z, cfg)

        status = "PARTIAL" if n_gaps else "SUCCEEDED"

        meta["status"] = status



        expected = obs["trend"] + obs["seasonal"]

        table = pd.DataFrame({

            "month": obs.index.to_series().dt.strftime("%Y-%m").values,

            "country": cfg["country"], "detector": cfg["detector"],

            "actual_gwh": obs["observed"].values,

            "expected_stl_gwh": expected.values,

            "trend_gwh": obs["trend"].values, "seasonal_gwh": obs["seasonal"].values,

            "residual_gwh": obs["remainder"].values,

            "residual_pct": (100 * obs["remainder"] / expected).values,

            "z_robust": z.values, "alert_level": levels.values,

            "alert_stl": (levels != "none").values,

            "direction": np.where(obs["remainder"] >= 0, "positive", "negative"),

            "is_provisional": (obs.index >= pd.Timestamp(cfg["provisional_from"])),

            "source_run_id": source_run, **meta})[TABLE_COLUMNS]

        table.round(4).to_csv(out / "detector_stl.csv", index=False)

        figures_dir = out / "figures"
        figures_dir.mkdir(parents=True, exist_ok=True)
        plot(res, levels[levels != "none"], figures_dir / "stl_plot.png")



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

        pd.DataFrame(columns=TABLE_COLUMNS).to_csv(out / "detector_stl.csv", index=False)

        print("[FAILED]", info["message"], file=sys.stderr)

        (out / "run_info_stl.json").write_text(json.dumps(info, indent=2))

        sys.exit(1)



    (out / "run_info_stl.json").write_text(json.dumps(info, indent=2))





if __name__ == "__main__":

    main()