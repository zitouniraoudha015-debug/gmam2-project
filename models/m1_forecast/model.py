"""TEIP M1: reproducible monthly electricity demand forecasting.

Run on Windows (from any directory):
    py model.py

Install:
    py -m pip install pandas numpy matplotlib statsmodels scikit-learn

This standalone baseline uses a univariate SARIMAX and a seasonal-naive
reference. It deliberately does NOT pretend to model GDP, weather, or
policy interventions without known future values for those covariates.
"""

from __future__ import annotations

import argparse
import json
import logging
import warnings
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")  # render PNG without an open GUI
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error
from statsmodels.graphics.tsaplots import plot_acf
from statsmodels.tsa.statespace.sarimax import SARIMAX

DEFAULT_INPUT = Path(r"C:\Users\Adam\Desktop\TEIP\data\models_input\m1\master_monthly.csv")
DEFAULT_OUTPUT = Path(r"C:\Users\Adam\Desktop\TEIP\data\models_output\m1")
DATE_CANDIDATES = ("month", "date", "period", "ds", "timestamp", "year_month", "mois")
DEMAND_CANDIDATES = (
    "demand_gwh", "electricity_demand_gwh", "consumption_gwh", "actual_gwh",
    "total_demand_gwh", "demand", "electricity_demand", "consumption",
    "demande_gwh", "demande",
)
LOG = logging.getLogger("teip.m1")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="TEIP M1 monthly demand forecasting")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--date-column", default=None)
    parser.add_argument("--target-column", default=None)
    parser.add_argument("--horizon", type=int, default=12)
    parser.add_argument("--holdout", type=int, default=6)
    parser.add_argument("--backtest-origins", type=int, default=4)
    parser.add_argument("--no-seasonal", action="store_true", help="Disable annual seasonality")
    return parser.parse_args()


def resolve_column(columns: list[str], supplied: str | None, candidates: tuple[str, ...], kind: str) -> str:
    normal = {c.strip().lower(): c for c in columns}
    if supplied:
        if supplied in columns:
            return supplied
        if supplied.lower() in normal:
            return normal[supplied.lower()]
        raise ValueError(f"Unknown {kind} column: {supplied!r}. Available: {columns}")
    for candidate in candidates:
        if candidate in normal:
            return normal[candidate]
    raise ValueError(
        f"Cannot identify {kind} column. Available: {columns}. "
        f"Pass --{'date-column' if kind == 'date' else 'target-column'} COLUMN_NAME."
    )


def read_data(path: Path, date_column: str | None, target_column: str | None) -> pd.Series:
    if not path.is_file():
        raise FileNotFoundError(f"Input CSV not found: {path}")
    df = pd.read_csv(path, sep=None, engine="python", encoding="utf-8-sig")
    df.columns = df.columns.str.strip()
    date_col = resolve_column(df.columns.tolist(), date_column, DATE_CANDIDATES, "date")
    target_col = resolve_column(df.columns.tolist(), target_column, DEMAND_CANDIDATES, "target")

    # Support YYYY-MM, YYYY/MM, ISO timestamps, and ordinary dates.
    raw_dates = df[date_col].astype(str).str.strip()
    dates = pd.to_datetime(raw_dates, errors="coerce")
    # Mixed date strings occasionally need per-element parsing in newer pandas.
    if dates.isna().any():
        dates = pd.to_datetime(raw_dates, errors="coerce", format="mixed")
    if dates.isna().any():
        samples = raw_dates[dates.isna()].head(5).tolist()
        raise ValueError(f"Invalid dates in {date_col}: {samples}")
    periods = dates.dt.to_period("M")
    if periods.duplicated().any():
        dup = periods[periods.duplicated()].astype(str).tolist()[:5]
        raise ValueError(f"Duplicate months in CSV: {dup}. Resolve duplicates before running M1.")

    raw_values = df[target_col]
    values = pd.to_numeric(raw_values, errors="coerce")
    if values.isna().any():
        # Only accept comma decimals if the entire column is text with decimal commas.
        values = pd.to_numeric(raw_values.astype(str).str.replace(",", ".", regex=False), errors="coerce")
    if values.isna().any():
        raise ValueError(f"Missing/non-numeric target values in {target_col}; no silent imputation is applied.")
    if (values < 0).any():
        raise ValueError(f"Negative demand values in {target_col}; verify units and data.")

    series = pd.Series(values.to_numpy(dtype=float), index=pd.PeriodIndex(periods, freq="M"), name="demand_gwh").sort_index()
    expected = pd.period_range(series.index.min(), series.index.max(), freq="M")
    missing = expected.difference(series.index)
    if len(missing):
        raise ValueError(
            f"Missing {len(missing)} monthly observations: {', '.join(map(str, missing[:12]))}. "
            "Missing months are not silently filled."
        )
    if len(series) < 24:
        raise ValueError("At least 24 contiguous monthly observations are needed for this module.")
    LOG.info("Loaded %d months, %s to %s; target: %s", len(series), series.index[0], series.index[-1], target_col)
    return series


def seasonal_naive(history: pd.Series, horizon: int) -> np.ndarray:
    """Last observed same-month values; robust to horizons over 12."""
    if len(history) < 12:
        raise ValueError("Seasonal naive needs at least 12 months of history")
    last_year = history.iloc[-12:].to_numpy(dtype=float)
    return np.resize(last_year, horizon)


def model_spec(n_train: int, no_seasonal: bool = False) -> dict[str, Any]:
    # A compact and stable specification for small (e.g. 78-month) datasets.
    seasonal = (1, 0, 0, 12) if n_train >= 36 and not no_seasonal else (0, 0, 0, 0)
    return {"order": (1, 1, 0), "seasonal_order": seasonal, "trend": "n"}


def fit_model(train: pd.Series, no_seasonal: bool = False):
    spec = model_spec(len(train), no_seasonal)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=UserWarning)
        fit = SARIMAX(
            train.to_timestamp(),
            order=spec["order"],
            seasonal_order=spec["seasonal_order"],
            trend=spec["trend"],
            enforce_stationarity=False,
            enforce_invertibility=False,
        ).fit(disp=False, maxiter=150)
    return fit, spec


def calculate_metrics(actual: np.ndarray, pred: np.ndarray, training: pd.Series) -> dict[str, float]:
    actual = np.asarray(actual, dtype=float)
    pred = np.asarray(pred, dtype=float)
    mae = float(mean_absolute_error(actual, pred))
    rmse = float(np.sqrt(mean_squared_error(actual, pred)))
    denom = np.abs(actual)
    mape = float(np.mean(np.abs((actual[denom > 1e-10] - pred[denom > 1e-10]) / denom[denom > 1e-10])) * 100) if np.any(denom > 1e-10) else np.nan
    seasonal_diffs = np.abs(training.to_numpy()[12:] - training.to_numpy()[:-12])
    mase_denom = float(np.mean(seasonal_diffs)) if len(seasonal_diffs) else np.nan
    mase = float(mae / mase_denom) if np.isfinite(mase_denom) and mase_denom > 0 else np.nan
    r2 = float(1 - np.sum((actual - pred) ** 2) / np.sum((actual - actual.mean()) ** 2)) if len(actual) > 1 and np.sum((actual - actual.mean()) ** 2) > 0 else np.nan
    return {"mae_gwh": mae, "rmse_gwh": rmse, "mape_pct": mape, "mase": mase, "r2": r2}


def evaluate_holdout(series: pd.Series, n_test: int, no_seasonal: bool) -> tuple[pd.DataFrame, pd.DataFrame]:
    train, test = series.iloc[:-n_test], series.iloc[-n_test:]
    fit, _ = fit_model(train, no_seasonal)
    sarimax_values = np.asarray(fit.get_forecast(steps=n_test).predicted_mean, dtype=float)
    baseline_values = seasonal_naive(train, n_test)
    metrics = []
    for name, predictions in (("seasonal_naive", baseline_values), ("sarimax", sarimax_values)):
        metrics.append({"model": name, "evaluation": "final_holdout", "horizon_months": n_test, **calculate_metrics(test.to_numpy(), predictions, train)})
    predicted = pd.DataFrame({
        "month": test.index.astype(str),
        "actual_gwh": test.to_numpy(),
        "seasonal_naive_gwh": baseline_values,
        "sarimax_gwh": sarimax_values,
        "sarimax_residual_gwh": test.to_numpy() - sarimax_values,
    })
    return predicted, pd.DataFrame(metrics)


def rolling_backtest(series: pd.Series, test_size: int, max_origins: int, no_seasonal: bool) -> pd.DataFrame:
    """Expanding window, multiple origins, metrics by horizons 1/3/6/12.

    The untouched final holdout is excluded from this selection backtest.
    Each origin fits solely on its past. Origins chosen ~6 months apart.
    """
    historic = series.iloc[:-test_size]
    horizons = [h for h in (1, 3, 6, 12) if h <= len(historic) - 24]
    if not horizons:
        return pd.DataFrame()
    max_h = max(horizons)
    last_origin = len(historic) - max_h
    min_origin = 24
    available = list(range(last_origin, min_origin - 1, -6))[:max_origins]
    rows: list[dict[str, Any]] = []
    for origin in reversed(available):
        train = historic.iloc[:origin]
        actual = historic.iloc[origin:origin + max_h]
        LOG.info("Backtest origin %s", train.index[-1])
        try:
            fit, _ = fit_model(train, no_seasonal)
            sarimax_pred = np.asarray(fit.get_forecast(steps=max_h).predicted_mean, dtype=float)
        except Exception as exc:
            LOG.warning("SARIMAX backtest failed at %s: %s", train.index[-1], exc)
            sarimax_pred = None
        baseline_pred = seasonal_naive(train, max_h)
        for h in horizons:
            for model, pred in (("seasonal_naive", baseline_pred), ("sarimax", sarimax_pred)):
                if pred is None:
                    continue
                metrics = calculate_metrics(actual.iloc[:h].to_numpy(), pred[:h], train)
                rows.append({"origin": str(train.index[-1]), "model": model, "horizon_months": h, **metrics})
    return pd.DataFrame(rows)


def future_forecast(series: pd.Series, horizon: int, no_seasonal: bool) -> tuple[pd.DataFrame, Any, dict[str, Any]]:
    fit, spec = fit_model(series, no_seasonal)
    res = fit.get_forecast(steps=horizon)
    mean = np.asarray(res.predicted_mean, dtype=float)
    ci80 = np.asarray(res.conf_int(alpha=0.20), dtype=float)
    ci95 = np.asarray(res.conf_int(alpha=0.05), dtype=float)
    months = pd.period_range(series.index[-1] + 1, periods=horizon, freq="M")
    output = pd.DataFrame({
        "month": months.astype(str), "forecast_gwh": mean,
        "lower_80": ci80[:, 0], "upper_80": ci80[:, 1],
        "lower_95": ci95[:, 0], "upper_95": ci95[:, 1],
        "model": "sarimax", "horizon": np.arange(1, horizon + 1),
    })
    return output, fit, spec


def save_plot(fig: plt.Figure, path: Path):
    fig.savefig(path, dpi=165, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    LOG.info("Saved %s", path)


def plot_series(series: pd.Series, figures: Path):
    fig, ax = plt.subplots(figsize=(12, 4.5))
    ax.plot(series.index.to_timestamp(), series.to_numpy(), color="#087e70", linewidth=2)
    ax.set(title="Tunisia monthly electricity demand — observed", ylabel="Demand (GWh)", xlabel="Month")
    ax.grid(alpha=0.2)
    save_plot(fig, figures / "01_demand_history.png")


def plot_seasonality(series: pd.Series, figures: Path):
    df = pd.DataFrame({"value": series.to_numpy(), "year": series.index.year, "month": series.index.month})
    fig, ax = plt.subplots(figsize=(12, 4.5))
    for year, part in df.groupby("year"):
        ax.plot(part["month"], part["value"], marker="o", linewidth=1.4, label=str(year), alpha=.75)
    ax.set(xticks=np.arange(1, 13), xlabel="Month of year", ylabel="Demand (GWh)", title="Demand seasonality by year")
    ax.legend(loc="upper left", ncol=4, fontsize=8)
    ax.grid(alpha=.18)
    save_plot(fig, figures / "02_monthly_seasonality.png")


def plot_holdout(predicted: pd.DataFrame, figures: Path):
    x = pd.to_datetime(predicted["month"])
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(x, predicted["actual_gwh"], marker="o", color="#0d3f3a", label="Actual")
    ax.plot(x, predicted["seasonal_naive_gwh"], marker="s", color="#9b7653", label="Seasonal naive")
    ax.plot(x, predicted["sarimax_gwh"], marker="^", color="#18ad86", label="SARIMAX")
    ax.set(title="Untouched final holdout — predictions vs actual", ylabel="Demand (GWh)")
    ax.legend()
    ax.grid(alpha=.2)
    save_plot(fig, figures / "03_holdout_comparison.png")


def plot_future(series: pd.Series, forecast: pd.DataFrame, figures: Path):
    history = series.iloc[-min(36, len(series)):]
    x = pd.to_datetime(forecast["month"])
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(history.index.to_timestamp(), history.to_numpy(), color="#1a4542", lw=2, label="Observed")
    ax.plot(x, forecast["forecast_gwh"], color="#0ba77f", lw=2.5, marker="o", ms=3, label="Forecast")
    ax.fill_between(x, forecast["lower_95"].to_numpy(), forecast["upper_95"].to_numpy(), color="#17a47c", alpha=.12, label="95% interval")
    ax.fill_between(x, forecast["lower_80"].to_numpy(), forecast["upper_80"].to_numpy(), color="#17a47c", alpha=.25, label="80% interval")
    ax.axvline(series.index[-1].to_timestamp(), color="#758c88", ls="--", alpha=.7)
    ax.set(title="SARIMAX future demand forecast", ylabel="Demand (GWh)", xlabel="Month")
    ax.legend(loc="best")
    ax.grid(alpha=.2)
    save_plot(fig, figures / "04_future_forecast_intervals.png")


def plot_diagnostics(fit: Any, figures: Path):
    residuals = np.asarray(fit.resid, dtype=float)
    residuals = residuals[np.isfinite(residuals)]
    if len(residuals) <= 3:
        return
    fig, axes = plt.subplots(2, 2, figsize=(12, 7))
    axes[0, 0].plot(residuals, color="#087e70")
    axes[0, 0].set_title("SARIMAX residuals")
    axes[0, 1].hist(residuals, bins=max(5, min(18, len(residuals) // 3)), color="#16ad87", edgecolor="white")
    axes[0, 1].set_title("Residual distribution")
    plot_acf(residuals, ax=axes[1, 0], lags=min(24, len(residuals) // 2 - 1), zero=False)
    axes[1, 0].set_title("Residual autocorrelation")
    axes[1, 1].scatter(np.arange(len(residuals)), residuals, s=15, color="#087e70")
    axes[1, 1].axhline(0, color="black", linewidth=.8)
    axes[1, 1].set_title("Residuals around zero")
    fig.tight_layout()
    save_plot(fig, figures / "05_model_diagnostics.png")


def plot_backtest(backtest: pd.DataFrame, figures: Path):
    if backtest.empty:
        return
    summary = backtest.groupby(["model", "horizon_months"], as_index=False)["mase"].mean()
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for name, sub in summary.groupby("model"):
        ax.plot(sub["horizon_months"], sub["mase"], marker="o", label=name)
    ax.axhline(1, ls="--", color="#777777", linewidth=1, label="MASE = 1")
    ax.set(title="Expanding-window backtest — average MASE by horizon", xlabel="Forecast horizon (months)", ylabel="MASE")
    ax.legend()
    ax.grid(alpha=.2)
    save_plot(fig, figures / "06_backtest_mase.png")


def main() -> None:
    args = parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
    if args.horizon < 1 or args.holdout < 1 or args.backtest_origins < 0:
        raise ValueError("horizon and holdout must be positive; backtest-origins must be nonnegative")
    output = args.output.expanduser().resolve()
    figures = output / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    series = read_data(args.input.expanduser(), args.date_column, args.target_column)
    if len(series) - args.holdout < 24:
        raise ValueError("Holdout leaves fewer than 24 training months; reduce --holdout")

    holdout, metrics = evaluate_holdout(series, args.holdout, args.no_seasonal)
    backtest = rolling_backtest(series, args.holdout, args.backtest_origins, args.no_seasonal)
    future, fitted, spec = future_forecast(series, args.horizon, args.no_seasonal)
    run_id = "m1_" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    future["run_id"] = run_id
    future["dataset_version"] = "local_csv"
    future["model_version"] = "sarimax_baseline_v1"
    future["status"] = "SUCCEEDED"
    holdout["run_id"] = run_id
    metrics["run_id"] = run_id
    if not backtest.empty:
        backtest["run_id"] = run_id

    pd.DataFrame({"month": series.index.astype(str), "demand_gwh": series.to_numpy()}).to_csv(output / "observed_demand.csv", index=False)
    future.to_csv(output / "forecast_monthly_tunisia.csv", index=False)
    holdout.to_csv(output / "holdout_predictions.csv", index=False)
    metrics.to_csv(output / "forecast_metrics.csv", index=False)
    backtest.to_csv(output / "backtest_metrics.csv", index=False)

    plot_series(series, figures)
    plot_seasonality(series, figures)
    plot_holdout(holdout, figures)
    plot_future(series, future, figures)
    plot_diagnostics(fitted, figures)
    plot_backtest(backtest, figures)

    manifest = {
        "run_id": run_id, "status": "SUCCEEDED",
        "input_path": str(args.input.resolve()), "output_path": str(output),
        "source_period": [str(series.index.min()), str(series.index.max())],
        "observations": len(series), "holdout_months": args.holdout,
        "forecast_horizon_months": args.horizon, "model": "univariate SARIMAX",
        "order": list(spec["order"]), "seasonal_order": list(spec["seasonal_order"]),
        "warning": "Prediction intervals are model-based and not independently calibrated. No exogenous covariates are modeled.",
        "note": "The final holdout is excluded from backtest tuning. No missing months are imputed.",
        "created_utc": datetime.now(timezone.utc).isoformat(),
    }
    (output / "run_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    LOG.info("Success: %s", run_id)
    LOG.info("CSV and run manifest: %s", output)
    LOG.info("Figures: %s", figures)
    print("\nFinal holdout metrics:\n", metrics.drop(columns=["run_id"]).round(3).to_string(index=False))


if __name__ == "__main__":
    try:
        main()
    except (FileNotFoundError, ValueError) as exc:
        LOG.error("M1 input/configuration error: %s", exc)
        raise SystemExit(1) from exc
