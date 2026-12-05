"""M1 -> M2 bridge for the STL detector.

The consumption values STL uses after the cleaned series ends (2022-04 onward) are M1's INPUT
data (master_monthly_tunisia.csv). M1's backtest output repeats the same observed values for
its out-of-sample months (identical to the master, checked), so it adds no new numbers; what it
adds is the M1 run_id, which M2 records for provenance.

    data/models_output/m1/model_evaluation/backtest_predictions.csv   (M1 output, OPTIONAL)
        -> data/models_input/m2/oos_residuals_tunisia.csv             (month, actual_gwh, run_id)

If the M1 output is absent, an empty file is written and STL runs from the master alone.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

REQUIRED = {"month", "actual_gwh", "run_id"}


def write_empty_oos(out_csv: Path) -> None:
    """Header-only OOS file: STL then uses the M1 master alone and records no M1 run_id."""
    out_csv = Path(out_csv)
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(columns=["month", "actual_gwh", "run_id"]).to_csv(out_csv, index=False)


def build_oos(backtest_csv: Path, out_csv: Path) -> dict:
    """One row per month: actual_gwh and the M1 run_id. Raises if M1 output is unusable."""
    backtest_csv, out_csv = Path(backtest_csv), Path(out_csv)
    if not backtest_csv.exists():
        raise FileNotFoundError(f"M1 output not found: {backtest_csv}. Run M1 first.")
    df = pd.read_csv(backtest_csv)
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError(f"{backtest_csv.name}: missing columns {sorted(missing)}")
    df["actual_gwh"] = pd.to_numeric(df["actual_gwh"], errors="coerce")
    if df["actual_gwh"].isna().any() or (df["actual_gwh"] <= 0).any():
        raise ValueError(f"{backtest_csv.name}: missing or non-positive actual_gwh")
    spread = df.groupby("month")["actual_gwh"].nunique()
    if (spread > 1).any():
        bad = list(spread[spread > 1].index[:3])
        raise ValueError(f"{backtest_csv.name}: methods disagree on actual_gwh for {bad}")
    oos = (df.sort_values(["month", "run_id"]).groupby("month", as_index=False)
             .agg(actual_gwh=("actual_gwh", "first"), run_id=("run_id", "first")))
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    oos.to_csv(out_csv, index=False)
    return {
        "m1_source": str(backtest_csv.name),
        "m1_run_ids": sorted(oos["run_id"].dropna().unique().tolist()),
        "n_months": int(len(oos)),
        "first_month": str(oos["month"].min()),
        "last_month": str(oos["month"].max()),
    }
