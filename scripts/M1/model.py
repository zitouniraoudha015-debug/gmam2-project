"""TEIP M1 v3: reproducible monthly electricity demand forecasting with ensemble_v2.

Run on Windows (from any directory):
    py model.py
    py model.py --horizon 12
    py model.py --horizon 66 --predict-month 2030-06

Install:
    py -m pip install pandas numpy matplotlib scikit-learn statsmodels

What changed vs. the SARIMAX baseline
-------------------------------------
* The forecasting engine is now ``ensemble_v2`` = mean of
    - ridge_cal_meteo       (log demand/day ~ calendar + religious calendar + weather climatology + pop/GDP)
    - seasonal_index_level  (last-12-month level x average seasonal index of the last 3 years)
    - seasonal_avg2y        (average of the same month over the last 2 years)
* Same data cleaning as model_v2 (suspect months excluded from training/scoring and imputed
  for history, ``ctx_generation_gwh`` leakage column ignored, Ramadan + Eid al-Fitr + Eid al-Adha
  calendar estimated for any future month, population / GDP-per-capita projected in log-trend).
* SARIMAX is kept ONLY as a comparison model (disable with --no-sarimax) so the metrics files
  keep the same ``sarimax`` rows as before.
* Public API used by pipeline.py is unchanged:
    read_data(path, date_column, target_column) -> pd.Series
    future_forecast(series, horizon, no_seasonal) -> (DataFrame, fit, spec)
  (the Series carries the full cleaned feature frame in ``series.attrs`` so the exogenous
  features reach the model without changing pipeline.py).
* Every output file / column of the previous M1 is still written (same names, same columns),
  with a few extra columns/files appended (ensemble_v2 rows, bias_gwh, ramadan_share, eid_days,
  data_quality_report.csv, backtest_dense_summary.csv).
* Four CSV files are written in EXACTLY the layout of the reference files (same columns, same date
  format "YYYY-MM-01", same labels/rounding): forecast_monthly_tunisia.csv, forecast_metrics.csv,
  oos_residuals_tunisia.csv, feature_importance_model1.csv. The previous layouts are kept in
  forecast_future_tunisia.csv (12-month future forecast) and forecast_metrics_detailed.csv.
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
from sklearn.linear_model import RidgeCV

warnings.filterwarnings("ignore")
try:  # SARIMAX is now optional (comparison model only)
    from statsmodels.tsa.statespace.sarimax import SARIMAX
    HAS_SM = True
except Exception:  # pragma: no cover
    HAS_SM = False

DEFAULT_INPUT = Path(r"master_monthly.csv")
DEFAULT_OUTPUT = Path(r"output")
DATE_CANDIDATES = ("month", "date", "period", "ds", "timestamp", "year_month", "mois")
DEMAND_CANDIDATES = (
    "demand_gwh", "electricity_demand_gwh", "consumption_gwh", "actual_gwh",
    "total_demand_gwh", "demand", "electricity_demand", "consumption",
    "demande_gwh", "demande",
)
LOG = logging.getLogger("teip.m1")

MODEL_NAME = "ensemble_v2"
MODEL_VERSION = "ensemble_v2"
SARIMAX_NAME = "sarimax"

# ---------------------------------------------------------------------------- data-quality constants
SUSPECT_MONTHS = {
    "2026-04": "ligne identique a 2026-02 (demande + 3 colonnes ctx_*): copie probable",
    "2026-02": "ligne identique a 2026-04 (demande + 3 colonnes ctx_*): copie probable",
}
WATCH_MONTHS = {
    "2023-05": "demande identique a 2023-04 (1283 GWh)",
    "2024-11": "residu ~-11% vs calendrier+meteo",
    "2024-02": "residu ~-10% vs calendrier+meteo",
}
LEAKY_COLS = ["ctx_generation_gwh"]

# Optional explicit overrides of the estimated religious calendar, e.g.
# {"2027-02": {"ramadan_share": 0.71, "eid_days": 0}}
FUTURE_RELIGIOUS: dict[str, dict] = {}

CAL = ["s1", "c1", "s2", "c2", "wd_share", "ramadan_share", "eid_share", "covid_strict_share"]
WX = ["cdd_18_pd", "cdd_24_pd", "hdd_18_pd", "heatwave_days_pd", "temp_mean", "precipitation_mm_pd"]
ECON = ["log_pop", "log_gdp_pc"]
# Features that describe "events" (religious calendar, COVID, heatwaves); used for the no-events counterfactual.
EVENT_FEATURES = ["ramadan_share", "eid_share", "covid_strict_share", "heatwave_days_pd"]
# Ridge feature -> master_monthly column (for feature_importance_model1.csv)
RIDGE_TO_MASTER = {
    "s1": "month_sin", "c1": "month_cos", "s2": "month_of_year", "c2": "month_of_year",
    "wd_share": "working_days", "ramadan_share": "ramadan_share", "eid_share": "eid_days",
    "covid_strict_share": "covid_strict_share", "cdd_18_pd": "cdd_18", "cdd_24_pd": "cdd_24",
    "hdd_18_pd": "hdd_18", "heatwave_days_pd": "heatwave_days", "temp_mean": "temp_mean",
    "precipitation_mm_pd": "precipitation_mm", "log_pop": "population", "log_gdp_pc": "gdp_pc_constant_usd",
}
EXOG_REQUIRED = ["working_days", "ramadan_share", "eid_days", "covid_strict_share", "cdd_18", "cdd_24",
                 "hdd_18", "heatwave_days", "temp_mean", "precipitation_mm", "population",
                 "gdp_pc_constant_usd"]
FRAME_KEY = "m1_frame"
_LAST_FRAME: dict[str, Any] = {"frame": None}  # fallback when Series.attrs gets lost
_DENSE_CACHE: dict[tuple, pd.DataFrame] = {}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="TEIP M1 monthly demand forecasting (ensemble_v2)")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--date-column", default=None)
    parser.add_argument("--target-column", default=None)
    parser.add_argument("--horizon", type=int, default=12)
    parser.add_argument("--holdout", type=int, default=6)
    parser.add_argument("--backtest-origins", type=int, default=4)
    parser.add_argument("--no-seasonal", action="store_true",
                        help="Disable annual seasonality of the SARIMAX comparison model")
    parser.add_argument("--no-sarimax", action="store_true", help="Skip the SARIMAX comparison model")
    parser.add_argument("--predict-month", default=None, help="Print the forecast of one month, e.g. 2030-06")
    parser.add_argument("--pop-growth", type=float, default=None, help="Annual population growth (e.g. 0.005)")
    parser.add_argument("--gdp-growth", type=float, default=None, help="Annual GDP/capita growth (e.g. 0.015)")
    return parser.parse_args()


# ============================================================================ 1. RELIGIOUS CALENDAR & ECONOMY
def estimate_religious_calendar(per: pd.Period) -> dict:
    """Estimate ramadan_share and eid_days (Eid al-Fitr 3d + Eid al-Adha 3d) for any month."""
    key = str(per)
    if key in FUTURE_RELIGIOUS:
        return dict(FUTURE_RELIGIOUS[key])

    m_start = pd.Timestamp(per.start_time.date())
    m_end = pd.Timestamp(per.end_time.date())
    n_days = float(per.days_in_month)

    # Anchor: Ramadan 2026 starts 2026-02-18 (30 days). Each lunar year is ~354.367 days, so the k-th
    # Ramadan after (or before) the anchor starts at anchor + k * 354.367 days. Loop over enough lunar
    # years to cover any month between 2020 and 2035.
    anchor_2026 = pd.Timestamp("2026-02-18")
    lunar_year = 354.367
    ramadan_days = 0.0
    eid_days = 0

    for k in range(-8, 14):
        r_start = anchor_2026 + pd.Timedelta(days=int(round(lunar_year * k)))
        r_end = r_start + pd.Timedelta(days=29)
        if r_end < m_start - pd.Timedelta(days=100) or r_start > m_end:
            continue

        ov_start, ov_end = max(m_start, r_start), min(m_end, r_end)
        if ov_start <= ov_end:
            ramadan_days += (ov_end - ov_start).days + 1

        f_start = r_end + pd.Timedelta(days=1)  # Eid al-Fitr (3 days)
        f_end = f_start + pd.Timedelta(days=2)
        ov_start, ov_end = max(m_start, f_start), min(m_end, f_end)
        if ov_start <= ov_end:
            eid_days += (ov_end - ov_start).days + 1

        a_start = f_start + pd.Timedelta(days=69)  # Eid al-Adha (~70 days later, 3 days)
        a_end = a_start + pd.Timedelta(days=2)
        ov_start, ov_end = max(m_start, a_start), min(m_end, a_end)
        if ov_start <= ov_end:
            eid_days += (ov_end - ov_start).days + 1

    return dict(ramadan_share=float(np.clip(ramadan_days / n_days, 0.0, 1.0)), eid_days=int(min(eid_days, 6)))


def compute_hist_growth_rates(d: pd.DataFrame) -> tuple[float, float]:
    """Mean annual growth of population and GDP/capita over complete historical years."""
    valid = d[d["year"] < d["year"].max()].groupby("year")[["population", "gdp_pc_constant_usd"]].first()
    pop_g = float(valid["population"].pct_change().dropna().mean()) if len(valid) > 1 else 0.005
    gdp_g = float(valid["gdp_pc_constant_usd"].pct_change().dropna().mean()) if len(valid) > 1 else 0.014
    return pop_g, gdp_g


# ============================================================================ 2. DATA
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


def prepare_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Add flags + engineered features to a frame that has ``month`` (YYYY-MM) and ``demand_gwh``."""
    d = frame.copy().reset_index(drop=True)
    p = pd.PeriodIndex(d["month"], freq="M")
    d["p"] = p
    d["year"] = np.asarray(p.year)
    d["month_of_year"] = np.asarray(p.month)
    d["days_in_month"] = np.asarray(p.days_in_month)
    d["ok"] = ~d["month"].isin(SUSPECT_MONTHS)
    if "demand_provisional" not in d:
        d["demand_provisional"] = 0
    d["demand_provisional"] = d["demand_provisional"].fillna(0).astype(int)

    has_exog = all(c in d for c in EXOG_REQUIRED) and not d[EXOG_REQUIRED].isna().any().any()
    d.attrs["has_exog"] = bool(has_exog)
    if not has_exog:
        LOG.warning("Exogenous columns missing/incomplete: ensemble falls back to seasonal components only.")
        return d

    d["wd_share"] = d["working_days"] / d["days_in_month"]
    d["eid_share"] = d["eid_days"] / d["days_in_month"]
    ang = 2 * np.pi * d["month_of_year"] / 12
    d["s1"], d["c1"], d["s2"], d["c2"] = np.sin(ang), np.cos(ang), np.sin(2 * ang), np.cos(2 * ang)
    for c in ["cdd_18", "cdd_24", "hdd_18", "heatwave_days", "precipitation_mm"]:
        d[c + "_pd"] = d[c] / d["days_in_month"]
    d["log_pop"] = np.log(d["population"].astype(float))
    d["log_gdp_pc"] = np.log(d["gdp_pc_constant_usd"].astype(float))
    if "public_holidays_weekday" not in d:  # derive from the calendar
        weekdays = [int((pd.date_range(q.start_time, q.end_time).weekday < 5).sum()) for q in p]
        d["public_holidays_weekday"] = np.asarray(weekdays) - d["working_days"]
    return d


def read_data(path: Path, date_column: str | None, target_column: str | None) -> pd.Series:
    """Load the CSV, validate it and return the demand Series (raw, nothing imputed).

    The cleaned feature frame is attached to ``series.attrs['m1_frame']`` for ensemble_v2.
    """
    if not path.is_file():
        raise FileNotFoundError(f"Input CSV not found: {path}")
    df = pd.read_csv(path, sep=None, engine="python", encoding="utf-8-sig")
    df.columns = df.columns.str.strip()
    date_col = resolve_column(df.columns.tolist(), date_column, DATE_CANDIDATES, "date")
    target_col = resolve_column(df.columns.tolist(), target_column, DEMAND_CANDIDATES, "target")

    raw_dates = df[date_col].astype(str).str.strip()
    dates = pd.to_datetime(raw_dates, errors="coerce")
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

    # Full feature frame, same row order as the series.
    frame = df.copy()
    frame["month"] = periods.astype(str).to_numpy()
    frame["demand_gwh"] = values.to_numpy(dtype=float)
    frame = frame.sort_values("month").reset_index(drop=True)
    frame = frame.drop(columns=[c for c in LEAKY_COLS if c in frame])
    frame = prepare_frame(frame)
    series.attrs[FRAME_KEY] = frame
    _LAST_FRAME["frame"] = frame
    LOG.info("Loaded %d months, %s to %s; target: %s", len(series), series.index[0], series.index[-1], target_col)
    return series


def data_quality_report(frame: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict] = []

    def add(sev: str, check: str, detail: str):
        rows.append(dict(severity=sev, check=check, detail=detail))

    add("OK", "continuite", f"{len(frame)} mois contigus {frame.p.iloc[0]} -> {frame.p.iloc[-1]}")
    if {"days_in_month", "weekend_days", "public_holidays_weekday", "working_days"} <= set(frame.columns):
        wd = frame.days_in_month - frame.weekend_days - frame.public_holidays_weekday
        add("OK" if (wd == frame.working_days).all() else "ERREUR", "working_days", "= jours - weekends - feries")
    for m, why in SUSPECT_MONTHS.items():
        if m in set(frame.month):
            add("CORRIGE", "valeur_suspecte", f"{m}: {why} -> exclu entrainement/scoring, impute pour l'historique")
    for m, why in WATCH_MONTHS.items():
        if m in set(frame.month):
            add("A VERIFIER", "valeur_a_verifier", f"{m}: {why}")
    nprov = int(frame.demand_provisional.sum())
    if nprov:
        last = frame.month[frame.demand_provisional == 1].iloc[-1]
        add("ATTENTION", "provisoire", f"{nprov} mois provisoires (dernier: {last})")
    add("INFO", "fuite_cible", f"colonnes {LEAKY_COLS} ignorees (identiques a la cible)")
    add("INFO", "eco_projection", "population et gdp_pc projetes en tendance (hypothese tendancielle)")
    add("INFO", "lags", "demand_lag*/roll3 non utilises (inutilisables a h>1 sans recursion)")
    if not frame.attrs.get("has_exog", False):
        add("ATTENTION", "exogenes", "colonnes exogenes manquantes: ensemble reduit aux composantes saisonnieres")
    return pd.DataFrame(rows)


def extend_future(d: pd.DataFrame, H: int, pop_growth: float | None = None,
                  gdp_growth: float | None = None) -> pd.DataFrame:
    """Append H future rows: calendar + full religious calendar + pop/GDP projection."""
    has_exog = bool(d.attrs.get("has_exog", False))
    if H <= 0:
        return d.copy()
    last = d.p.iloc[-1]
    rows = []
    if has_exog:
        hol = d.groupby("month_of_year").public_holidays_weekday.mean().round()
        hist_pop_g, hist_gdp_g = compute_hist_growth_rates(d)
        pg = hist_pop_g if pop_growth is None else float(pop_growth)
        gg = hist_gdp_g if gdp_growth is None else float(gdp_growth)
        base_year = int(d["year"].iloc[-1])
        base_pop = float(d["population"].iloc[-1])
        base_gdp = float(d["gdp_pc_constant_usd"].iloc[-1])

    for k in range(1, H + 1):
        per = last + k
        days = pd.date_range(per.start_time, per.end_time)
        row = dict(month=str(per), p=per, year=per.year, month_of_year=per.month,
                   days_in_month=len(days), ok=False, demand_gwh=np.nan, demand_provisional=0)
        if has_exog:
            we = int((days.weekday >= 5).sum())
            moy = per.month
            rel = estimate_religious_calendar(per)
            ang = 2 * np.pi * moy / 12
            wdays = len(days) - we - hol[moy]
            yrs_ahead = max(0, per.year - base_year)
            proj_pop = base_pop * ((1.0 + pg) ** yrs_ahead)
            proj_gdp = base_gdp * ((1.0 + gg) ** yrs_ahead)
            row.update(
                wd_share=wdays / len(days), ramadan_share=rel["ramadan_share"],
                eid_days=rel["eid_days"], eid_share=rel["eid_days"] / len(days), covid_strict_share=0.0,
                s1=np.sin(ang), c1=np.cos(ang), s2=np.sin(2 * ang), c2=np.cos(2 * ang),
                population=proj_pop, gdp_pc_constant_usd=proj_gdp,
                log_pop=np.log(proj_pop), log_gdp_pc=np.log(proj_gdp),
            )
        rows.append(row)
    out = pd.concat([d, pd.DataFrame(rows)], ignore_index=True)
    out.attrs["has_exog"] = has_exog
    return out


# ============================================================================ 3. MODELS
class Forecaster:
    """All models share the signature f(t, H): fit on rows [:t], forecast rows [t:t+H] in GWh."""

    def __init__(self, df: pd.DataFrame, n_hist: int, no_seasonal: bool = False):
        self.df, self.n, self.no_seasonal = df, n_hist, no_seasonal
        self.exog = bool(df.attrs.get("has_exog", False))
        self.dim = df.days_in_month.values.astype(float)
        self.moy = df.month_of_year.values
        self.ok = df.ok.values.astype(bool)
        self.y_raw = df.demand_gwh.values.astype(float)
        self.start = df.p.iloc[0].start_time
        self.y = self._fill_suspect()

    def _fill_suspect(self) -> np.ndarray:
        y = self.y_raw.copy()
        n = self.n
        bad = ~self.ok[:n]
        if not bad.any():
            return y
        m = self.ok[:n]
        if self.exog:
            X = self.df[CAL + WX + ECON].values[:n]
            mu, sd = X[m].mean(0), X[m].std(0) + 1e-9
            r = RidgeCV(alphas=np.logspace(-2, 2, 15)).fit((X[m] - mu) / sd, np.log(y[:n][m] / self.dim[:n][m]))
            y[:n][bad] = np.exp(r.predict((X[bad] - mu) / sd)) * self.dim[:n][bad]
        else:  # same-month per-day average over the valid months
            ypd = y[:n] / self.dim[:n]
            for i in np.where(bad)[0]:
                same = m & (self.moy[:n] == self.moy[i])
                y[i] = (ypd[same].mean() if same.any() else ypd[m].mean()) * self.dim[i]
        return y

    # --- components -----------------------------------------------------------------------
    def snaive(self, t, H):
        return np.resize(self.y[t - 12:t], H)

    def savg(self, t, H):
        return np.resize((self.y[t - 12:t] + self.y[t - 24:t - 12]) / 2, H)

    def sidx(self, t, H):
        ypd = self.y[:t] / self.dim[:t]
        m = self.moy[:t]
        lvl = ypd[-12:].mean()
        k = min(3, t // 12)
        idx = {}
        for mm in range(1, 13):
            r = []
            for j in range(1, k + 1):
                seg = ypd[t - 12 * j:t - 12 * (j - 1)]
                ms = m[t - 12 * j:t - 12 * (j - 1)]
                r.append(seg[ms == mm][0] / seg.mean())
            idx[mm] = np.mean(r)
        return np.array([lvl * idx[self.moy[t + h]] * self.dim[t + h] for h in range(H)])

    def _wx_future(self, t, H, cols=None):
        cols = list(WX if cols is None else cols)
        cl = self.df.iloc[:t].groupby("month_of_year")[cols].mean()
        return cl.loc[self.moy[t:t + H]].values  # weather = same-month climatology (not a weather forecast)

    def _ridge_fit(self, t, drop=()):
        cal = [c for c in CAL if c not in drop]
        wx = [c for c in WX if c not in drop]
        mtr = self.ok[:t]
        Xtr = self.df[cal + wx + ECON].values[:t][mtr]
        ytr = np.log(self.y[:t][mtr] / self.dim[:t][mtr])
        mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
        mdl = RidgeCV(alphas=np.logspace(-2, 2, 15)).fit((Xtr - mu) / sd, ytr)
        return mdl, mu, sd, cal, wx

    def ridge(self, t, H, drop=()):
        mdl, mu, sd, cal, wx = self._ridge_fit(t, drop)
        Xte = np.hstack([self.df[cal].values[t:t + H], self._wx_future(t, H, wx), self.df[ECON].values[t:t + H]])
        return np.exp(mdl.predict((Xte - mu) / sd)) * self.dim[t:t + H]

    def ridge_importance(self) -> pd.Series:
        """Share of |standardised ridge coefficient| per master_monthly column (sums to 1)."""
        mdl, _, _, cal, wx = self._ridge_fit(self.n)
        names = [RIDGE_TO_MASTER[c] for c in cal + wx + ECON]
        s = pd.Series(np.abs(mdl.coef_), index=names).groupby(level=0).sum()
        return s / s.sum()

    def ensemble(self, t, H):
        parts = [self.sidx(t, H), self.savg(t, H)]
        if self.exog:
            parts.insert(0, self.ridge(t, H))
        return np.mean(parts, axis=0)

    def ensemble_no_events(self, t, H):
        """Ensemble minus the estimated event effect (ridge with vs without event features)."""
        ens = self.ensemble(t, H)
        if not self.exog:
            return ens
        return ens - (self.ridge(t, H) - self.ridge(t, H, EVENT_FEATURES))

    def sarimax(self, t, H):
        seas = (1, 0, 0, 12) if t >= 36 and not self.no_seasonal else (0, 0, 0, 0)
        s = pd.Series(self.y[:t], index=pd.date_range(self.start, periods=t, freq="MS"))
        fit = SARIMAX(s, order=(1, 1, 0), seasonal_order=seas, trend="n",
                      enforce_stationarity=False, enforce_invertibility=False).fit(disp=False, maxiter=150)
        return np.asarray(fit.get_forecast(H).predicted_mean, dtype=float)

    def models(self, with_sarimax: bool = True) -> dict:
        m = {"seasonal_naive": self.snaive, "seasonal_avg2y": self.savg, "seasonal_index_level": self.sidx}
        if self.exog:
            m["ridge_cal_meteo"] = self.ridge
        m[MODEL_NAME] = self.ensemble
        if with_sarimax and HAS_SM:
            m[SARIMAX_NAME] = self.sarimax
        return m


class EnsembleFit:
    """Light stand-in for the old SARIMAX results object (exposes ``resid`` for the diagnostics plot)."""

    def __init__(self, resid: np.ndarray, components: list[str]):
        self.resid = np.asarray(resid, dtype=float)
        self.components = components


def model_spec(n_train: int, no_seasonal: bool = False) -> dict[str, Any]:
    """SARIMAX comparison-model spec (kept for compatibility)."""
    seasonal = (1, 0, 0, 12) if n_train >= 36 and not no_seasonal else (0, 0, 0, 0)
    return {"order": (1, 1, 0), "seasonal_order": seasonal, "trend": "n"}


def ensemble_spec(F: Forecaster) -> dict[str, Any]:
    # order / seasonal_order are kept (empty) because pipeline.py does list(spec['order']).
    comps = (["ridge_cal_meteo"] if F.exog else []) + ["seasonal_index_level", "seasonal_avg2y"]
    return {"order": (), "seasonal_order": (), "trend": "n", "model": MODEL_NAME, "components": comps}


def seasonal_naive(history: pd.Series, horizon: int) -> np.ndarray:
    """Last observed same-month values; robust to horizons over 12."""
    if len(history) < 12:
        raise ValueError("Seasonal naive needs at least 12 months of history")
    return np.resize(history.iloc[-12:].to_numpy(dtype=float), horizon)


# ============================================================================ 4. FRAME / FORECASTER FACTORY
def _resolve_frame(series: pd.Series, frame: pd.DataFrame | None) -> pd.DataFrame:
    """Find the cleaned feature frame matching ``series``; fall back to a seasonal-only frame."""
    n = len(series)
    months = series.index.astype(str).tolist()
    for cand in (frame, series.attrs.get(FRAME_KEY), _LAST_FRAME.get("frame")):
        if cand is not None and len(cand) >= n and cand["month"].iloc[:n].tolist() == months:
            return cand.iloc[:n].copy().assign(demand_gwh=series.to_numpy(dtype=float)).pipe(_keep_attrs, cand)
    LOG.warning("No matching feature frame for this series: using seasonal components only.")
    base = pd.DataFrame({"month": months, "demand_gwh": series.to_numpy(dtype=float)})
    return prepare_frame(base)


def _keep_attrs(df: pd.DataFrame, src: pd.DataFrame) -> pd.DataFrame:
    df.attrs.update(src.attrs)
    return df


def build_forecaster(series: pd.Series, horizon: int = 0, no_seasonal: bool = False, frame: pd.DataFrame | None = None,
                     pop_growth: float | None = None, gdp_growth: float | None = None) -> Forecaster:
    base = _resolve_frame(series, frame)
    ext = extend_future(base, horizon, pop_growth, gdp_growth)
    return Forecaster(ext, len(series), no_seasonal)


# ============================================================================ 5. METRICS & EVALUATION
def mase_scale(train: np.ndarray) -> float:
    return float(np.mean(np.abs(train[12:] - train[:-12])))


def calculate_metrics(actual: np.ndarray, pred: np.ndarray, training: np.ndarray | pd.Series) -> dict[str, float]:
    actual = np.asarray(actual, dtype=float)
    pred = np.asarray(pred, dtype=float)
    training = np.asarray(training, dtype=float)
    err = actual - pred
    mae = float(np.mean(np.abs(err)))
    rmse = float(np.sqrt(np.mean(err ** 2)))
    denom = np.abs(actual)
    mape = float(np.mean(np.abs(err[denom > 1e-10] / denom[denom > 1e-10])) * 100) if np.any(denom > 1e-10) else np.nan
    scale = mase_scale(training) if len(training) > 12 else np.nan
    mase = float(mae / scale) if np.isfinite(scale) and scale > 0 else np.nan
    ss = np.sum((actual - actual.mean()) ** 2)
    r2 = float(1 - np.sum(err ** 2) / ss) if len(actual) > 1 and ss > 0 else np.nan
    return {"mae_gwh": mae, "mse_gwh2": float(np.mean(err ** 2)), "rmse_gwh": rmse, "mape_pct": mape, "mase": mase, "r2": r2,
            "bias_gwh": float(np.mean(pred - actual))}


def evaluate_holdout(series: pd.Series, n_test: int, no_seasonal: bool, with_sarimax: bool = True,
                     frame: pd.DataFrame | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    F = build_forecaster(series, 0, no_seasonal, frame)
    t = F.n - n_test
    preds = {}
    for name, f in F.models(with_sarimax).items():
        try:
            preds[name] = f(t, n_test)
        except Exception as exc:
            LOG.warning("%s failed on holdout: %s", name, exc)
    msk = F.ok[t:F.n]
    actual = F.y_raw[t:F.n]
    metrics = []
    for name, p in preds.items():
        if msk.sum() == 0:
            continue
        metrics.append({"model": name, "evaluation": "final_holdout", "horizon_months": n_test,
                        **calculate_metrics(actual[msk], p[msk], F.y[:t])})
    predicted = pd.DataFrame({"month": series.index[-n_test:].astype(str), "actual_gwh": actual,
                              "seasonal_naive_gwh": preds["seasonal_naive"]})
    if SARIMAX_NAME in preds:
        predicted["sarimax_gwh"] = preds[SARIMAX_NAME]
        predicted["sarimax_residual_gwh"] = actual - preds[SARIMAX_NAME]
    predicted["ensemble_v2_gwh"] = preds[MODEL_NAME]
    predicted["ensemble_v2_residual_gwh"] = actual - preds[MODEL_NAME]
    predicted["scored"] = msk
    predicted["provisional"] = F.df.demand_provisional.values[t:F.n]
    for name, p in preds.items():  # component models (extra columns)
        if name not in ("seasonal_naive", SARIMAX_NAME, MODEL_NAME):
            predicted[f"{name}_gwh"] = p
    return predicted, pd.DataFrame(metrics)


def rolling_backtest(series: pd.Series, test_size: int, max_origins: int, no_seasonal: bool,
                     with_sarimax: bool = True, frame: pd.DataFrame | None = None) -> pd.DataFrame:
    """Expanding window, multiple origins (~6 months apart), metrics by horizon 1/3/6/12.

    The untouched final holdout is excluded. Each origin fits solely on its past.
    """
    F = build_forecaster(series, 0, no_seasonal, frame)
    n_tr = F.n - test_size
    horizons = [h for h in (1, 3, 6, 12) if h <= n_tr - 24]
    if not horizons:
        return pd.DataFrame()
    max_h = max(horizons)
    origins = list(range(n_tr - max_h, 23, -6))[:max_origins][::-1]
    models = F.models(with_sarimax)
    rows: list[dict[str, Any]] = []
    for t in origins:
        LOG.info("Backtest origin %s", F.df.p.iloc[t - 1])
        for name, f in models.items():
            try:
                pred = f(t, max_h)
            except Exception as exc:
                LOG.warning("%s backtest failed at %s: %s", name, F.df.p.iloc[t - 1], exc)
                continue
            for h in horizons:
                msk = F.ok[t:t + h]
                if msk.sum() == 0:
                    continue
                rows.append({"origin": str(F.df.p.iloc[t - 1]), "model": name, "horizon_months": h,
                             **calculate_metrics(F.y_raw[t:t + h][msk], pred[:h][msk], F.y[:t])})
    return pd.DataFrame(rows)


def dense_backtest(F: Forecaster, models: dict, T: int) -> pd.DataFrame:
    """Monthly origins from the 36th month to T-2, horizons 1..12; SARIMAX excluded (too slow)."""
    t0 = 36 if T - 36 >= 2 else 24
    recs = []
    for name, f in models.items():
        if name == SARIMAX_NAME:
            continue
        for t in range(t0, T - 1):
            H = min(12, T - t)
            pred = f(t, H)
            scale = mase_scale(F.y[:t])
            for h in range(H):
                if F.ok[t + h]:
                    recs.append(dict(model=name, origin=str(F.df.p.iloc[t - 1]), h=h + 1,
                                     actual=F.y_raw[t + h], pred=pred[h], scale=scale))
    r = pd.DataFrame(recs)
    if r.empty:
        return r
    r["ae"] = (r.actual - r.pred).abs()
    r["ape"] = r.ae / r.actual * 100
    r["ase"] = r.ae / r.scale
    return r


def summarize_dense(r: pd.DataFrame) -> pd.DataFrame:
    if r.empty:
        return pd.DataFrame()
    groups = [("h1", [1]), ("h2-3", [2, 3]), ("h4-6", [4, 5, 6]), ("h7-12", list(range(7, 13))), ("tous", list(range(1, 13)))]
    rows = []
    for name, sub in r.groupby("model"):
        for g, hs in groups:
            s = sub[sub.h.isin(hs)]
            if s.empty:
                continue
            sse = ((s.actual - s.pred) ** 2).sum()
            sst = ((s.actual - s.actual.mean()) ** 2).sum()
            rows.append(dict(model=name, horizon=g, n=len(s), mae_gwh=s.ae.mean(),
                             mse_gwh2=sse / len(s), rmse_gwh=float(np.sqrt(sse / len(s))),
                             mape_pct=s.ape.mean(), mase=s.ase.mean(), r2=1 - sse / sst,
                             bias_gwh=(s.pred - s.actual).mean()))
    return pd.DataFrame(rows)


# ============================================================================ 6. FUTURE FORECAST
def empirical_intervals(mean, dense: pd.DataFrame):
    """80% / 95% bounds from the relative errors of a dense rolling backtest (per horizon, +/-2 neighbours)."""
    mean = np.asarray(mean, dtype=float)
    horizon = len(mean)
    if dense is None or dense.empty:
        LOG.warning("Not enough history for an empirical backtest: using +/-10%% / +/-15%% placeholder intervals.")
        return mean * 0.90, mean * 1.10, mean * 0.85, mean * 1.15
    dense = dense.assign(rel=(dense.pred - dense.actual) / dense.actual)
    lo80, hi80, lo95, hi95 = [], [], [], []
    for h in range(1, horizon + 1):
        he = min(h, 12)  # beyond 12 months, reuse the h7-12 error distribution (no extra widening)
        s = dense[dense.h.between(max(1, he - 2), min(12, he + 2))].rel
        if len(s) < 10:
            s = dense.rel
        m = mean[h - 1]
        q = s.quantile([0.025, 0.10, 0.90, 0.975]).to_numpy()
        lo80.append(min(m / (1 + q[2]), m)); hi80.append(max(m / (1 + q[1]), m))
        lo95.append(min(m / (1 + q[3]), m)); hi95.append(max(m / (1 + q[0]), m))
    return lo80, hi80, lo95, hi95


def future_forecast(series: pd.Series, horizon: int, no_seasonal: bool = False, *,
                    frame: pd.DataFrame | None = None, pop_growth: float | None = None,
                    gdp_growth: float | None = None) -> tuple[pd.DataFrame, Any, dict[str, Any]]:
    """ensemble_v2 forecast + empirical 80%/95% intervals (from the dense rolling backtest).

    Returns (forecast_df, fit, spec) exactly like the former SARIMAX version.
    """
    F = build_forecaster(series, horizon, no_seasonal, frame, pop_growth, gdp_growth)
    mean = np.asarray(F.ensemble(F.n, horizon), dtype=float)

    key = (str(series.index[-1]), F.n, F.exog, round(float(np.nansum(F.y_raw[:F.n])), 3))
    if key not in _DENSE_CACHE:
        _DENSE_CACHE.clear()
        _DENSE_CACHE[key] = dense_backtest(F, {MODEL_NAME: F.ensemble}, F.n)
    dense = _DENSE_CACHE[key]

    lo80, hi80, lo95, hi95 = empirical_intervals(mean, dense)

    fut = F.df.iloc[F.n:F.n + horizon]
    out = pd.DataFrame({
        "month": fut.month.values, "forecast_gwh": mean,
        "lower_80": lo80, "upper_80": hi80, "lower_95": lo95, "upper_95": hi95,
        "model": MODEL_NAME, "horizon": np.arange(1, horizon + 1),
    })
    if F.exog:
        out["ramadan_share"] = fut.ramadan_share.values
        out["eid_days"] = fut.eid_days.values.astype(int)

    h1 = dense[dense.h == 1].sort_values("origin") if not dense.empty else dense
    resid = (h1.actual - h1.pred).to_numpy() if not dense.empty and len(h1) > 3 else np.array([])
    return out, EnsembleFit(resid, ensemble_spec(F)["components"]), ensemble_spec(F)


# ============================================================================ 6b. REFERENCE-FORMAT OUTPUTS
REF_LABELS = [("seasonal_naive", "Seasonal_Naive"), ("sarimax", "SARIMAX"), ("ridge_cal_meteo", "Ridge_Cal_Meteo"),
              ("seasonal_index_level", "Seasonal_Index_Level"), ("seasonal_avg2y", "Seasonal_Avg2y"),
              (MODEL_NAME, MODEL_NAME)]
REF_METRIC_COLS = ["model", "MAE", "MAPE", "RMSE", "MASE", "R2", "horizon", "run_id"]
NON_FEATURES = ("month", "demand_gwh", "demand_gwh_per_day", "demand_provisional")


def final_test_forecast(holdout: pd.DataFrame, dense: pd.DataFrame, n_test: int, run_id: str) -> pd.DataFrame:
    """forecast_monthly_tunisia.csv: final-test forecasts with 80/95% intervals (reference layout)."""
    mean = holdout[f"{MODEL_NAME}_gwh"].to_numpy(dtype=float)
    sub = dense[dense.model == MODEL_NAME] if not dense.empty else dense
    lo80, hi80, lo95, hi95 = empirical_intervals(mean, sub)
    months = holdout["month"].astype(str).tolist()
    return pd.DataFrame({
        "month": [f"{m}-01" for m in months], "actual_gwh": holdout["actual_gwh"].to_numpy(dtype=float),
        "forecast_gwh": np.round(mean, 4), "lower_80": np.round(lo80, 4), "upper_80": np.round(hi80, 4),
        "lower_95": np.round(lo95, 4), "upper_95": np.round(hi95, 4),
        "model": MODEL_NAME, "horizon": f"H{n_test}", "fold": f"final_test_{months[0][:4]}",
        "run_id": run_id, "status": "SUCCEEDED",
    })


def reference_metrics(holdout: pd.DataFrame, n_test: int, run_id: str) -> pd.DataFrame:
    """forecast_metrics.csv (reference layout). MASE = MAE / MAE of seasonal naive on the same months."""
    h = holdout[holdout["scored"]]
    if h.empty:
        return pd.DataFrame(columns=REF_METRIC_COLS)
    a = h["actual_gwh"].to_numpy(dtype=float)
    mae_sn = float(np.mean(np.abs(a - h["seasonal_naive_gwh"].to_numpy(dtype=float))))
    sst = float(np.sum((a - a.mean()) ** 2))
    rows = []
    for key, label in REF_LABELS:
        col = f"{key}_gwh"
        if col not in h:
            continue
        e = a - h[col].to_numpy(dtype=float)
        mae = float(np.mean(np.abs(e)))
        rows.append({"model": label, "MAE": round(mae, 2), "MAPE": round(float(np.mean(np.abs(e) / a) * 100), 2),
                     "RMSE": round(float(np.sqrt(np.mean(e ** 2))), 2),
                     "MASE": round(mae / mae_sn, 3) if mae_sn > 0 else np.nan,
                     "R2": round(1 - float(np.sum(e ** 2)) / sst, 3) if len(a) > 1 and sst > 0 else np.nan,
                     "horizon": f"H{n_test}", "run_id": run_id})
    return pd.DataFrame(rows, columns=REF_METRIC_COLS)


def oos_residuals(F: Forecaster, n_test: int, run_id: str) -> pd.DataFrame:
    """oos_residuals_tunisia.csv: out-of-sample expected demand with / without events (reference layout).

    Expanding-window folds of 12 months starting at month 37 (then the final holdout fold), so every
    month from 2023-01 is predicted using only its past. with_events = ensemble_v2 forecast;
    no_events = same forecast minus the estimated effect of Ramadan/Eid/COVID/heatwave features.
    """
    n_tr = F.n - n_test
    t = 36 if n_tr - 36 >= 1 else 24
    folds = []
    while t < n_tr:
        folds.append((t, min(12, n_tr - t)))
        t += 12
    folds.append((n_tr, n_test))
    rows = []
    for t, H in folds:
        with_ev = F.ensemble(t, H)
        no_ev = F.ensemble_no_events(t, H)
        for i in range(H):
            rows.append({"month": f"{F.df.month.iloc[t + i]}-01", "actual_gwh": float(F.y_raw[t + i]),
                         "expected_no_events_gwh": round(float(no_ev[i]), 4),
                         "expected_with_events_gwh": round(float(with_ev[i]), 4), "run_id": run_id})
    return pd.DataFrame(rows)


def feature_importance_frame(F: Forecaster, input_columns: list[str]) -> pd.DataFrame:
    """feature_importance_model1.csv: all master_monthly features, importance sorted descending."""
    imp = F.ridge_importance()
    feats = [c for c in input_columns if c not in NON_FEATURES]
    feats += [c for c in imp.index if c not in feats]
    out = pd.DataFrame({"feature": feats, "importance": [float(imp.get(c, 0.0)) for c in feats]})
    out = out.sort_values("importance", ascending=False, kind="mergesort").reset_index(drop=True)
    out["importance"] = out["importance"].round(8)
    return out


# ============================================================================ 7. PLOTS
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
    ax.plot(x, predicted["actual_gwh"], marker="o", color="#0d3f3a", label="Actual", lw=2)
    ax.plot(x, predicted["seasonal_naive_gwh"], marker="s", ls="--", color="#9b7653", label="Seasonal naive")
    if "sarimax_gwh" in predicted:
        ax.plot(x, predicted["sarimax_gwh"], marker="^", ls="--", color="#c0392b", label="SARIMAX")
    ax.plot(x, predicted["ensemble_v2_gwh"], marker="D", color="#18ad86", label="ensemble_v2", lw=2)
    bad = predicted[~predicted["scored"]]
    if len(bad):
        ax.scatter(pd.to_datetime(bad["month"]), bad["actual_gwh"], s=160, facecolors="none", edgecolors="red",
                   label="suspect value (not scored)")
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
    ax.fill_between(x, forecast["lower_95"].to_numpy(), forecast["upper_95"].to_numpy(), color="#17a47c", alpha=.12, label="95% interval (empirical)")
    ax.fill_between(x, forecast["lower_80"].to_numpy(), forecast["upper_80"].to_numpy(), color="#17a47c", alpha=.25, label="80% interval (empirical)")
    ax.axvline(series.index[-1].to_timestamp(), color="#758c88", ls="--", alpha=.7)
    ax.set(title="ensemble_v2 future demand forecast", ylabel="Demand (GWh)", xlabel="Month")
    ax.legend(loc="best")
    ax.grid(alpha=.2)
    save_plot(fig, figures / "04_future_forecast_intervals.png")


def _acf(x: np.ndarray, nlags: int) -> np.ndarray:
    x = x - x.mean()
    den = np.sum(x ** 2)
    return np.array([np.sum(x[k:] * x[:len(x) - k]) / den for k in range(1, nlags + 1)])


def plot_diagnostics(fit: Any, figures: Path):
    residuals = np.asarray(fit.resid, dtype=float)
    residuals = residuals[np.isfinite(residuals)]
    if len(residuals) <= 3:
        return
    fig, axes = plt.subplots(2, 2, figsize=(12, 7))
    axes[0, 0].plot(residuals, color="#087e70")
    axes[0, 0].set_title("ensemble_v2 one-step backtest residuals (GWh)")
    axes[0, 1].hist(residuals, bins=max(5, min(18, len(residuals) // 3)), color="#16ad87", edgecolor="white")
    axes[0, 1].set_title("Residual distribution")
    nl = max(1, min(24, len(residuals) // 2 - 1))
    ac = _acf(residuals, nl)
    axes[1, 0].bar(np.arange(1, nl + 1), ac, color="#087e70")
    axes[1, 0].axhline(1.96 / np.sqrt(len(residuals)), ls="--", color="grey", lw=.8)
    axes[1, 0].axhline(-1.96 / np.sqrt(len(residuals)), ls="--", color="grey", lw=.8)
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
        ax.plot(sub["horizon_months"], sub["mase"], marker="o", label=name, lw=2.5 if name == MODEL_NAME else 1.2)
    ax.axhline(1, ls="--", color="#777777", linewidth=1, label="MASE = 1")
    ax.set(title="Expanding-window backtest — average MASE by horizon", xlabel="Forecast horizon (months)", ylabel="MASE")
    ax.legend(fontsize=8)
    ax.grid(alpha=.2)
    save_plot(fig, figures / "06_backtest_mase.png")


# ============================================================================ 8. MAIN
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
    with_sarimax = not args.no_sarimax
    frame = series.attrs[FRAME_KEY]

    quality = data_quality_report(frame)
    holdout, metrics = evaluate_holdout(series, args.holdout, args.no_seasonal, with_sarimax)
    backtest = rolling_backtest(series, args.holdout, args.backtest_origins, args.no_seasonal, with_sarimax)

    # Dense (monthly-origin) backtest on the training part only, for model comparison.
    Fb = build_forecaster(series, 0, args.no_seasonal)
    dense = dense_backtest(Fb, Fb.models(False), Fb.n - args.holdout)
    dense_summary = summarize_dense(dense)

    future, fitted, spec = future_forecast(series, args.horizon, args.no_seasonal,
                                           pop_growth=args.pop_growth, gdp_growth=args.gdp_growth)
    run_id = "run_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    future["run_id"] = run_id
    future["dataset_version"] = "local_csv"
    future["model_version"] = MODEL_VERSION
    future["status"] = "SUCCEEDED"
    holdout["run_id"] = run_id
    metrics["run_id"] = run_id
    if not backtest.empty:
        backtest["run_id"] = run_id

    pd.DataFrame({"month": series.index.astype(str), "demand_gwh": series.to_numpy()}).to_csv(output / "observed_demand.csv", index=False)
    future.to_csv(output / "forecast_future_tunisia.csv", index=False)      # 12-month future forecast
    holdout.to_csv(output / "holdout_predictions.csv", index=False)
    metrics.to_csv(output / "forecast_metrics_detailed.csv", index=False)   # previous (richer) metrics layout
    backtest.to_csv(output / "backtest_metrics.csv", index=False)

    # ---- the four files in the reference layout ----------------------------------------------
    ref_metrics = reference_metrics(holdout, args.holdout, run_id)
    ref_metrics.to_csv(output / "forecast_metrics.csv", index=False)
    final_fc = final_test_forecast(holdout, dense, args.holdout, run_id)
    final_fc.to_csv(output / "forecast_monthly_tunisia.csv", index=False)
    oos = oos_residuals(Fb, args.holdout, run_id)
    oos.to_csv(output / "oos_residuals_tunisia.csv", index=False)
    if Fb.exog:
        header = list(pd.read_csv(args.input.expanduser(), sep=None, engine="python", encoding="utf-8-sig", nrows=0).columns)
        feature_importance_frame(Fb, header).to_csv(output / "feature_importance_model1.csv", index=False)
    else:
        LOG.warning("No exogenous columns: feature_importance_model1.csv not written.")
    quality.to_csv(output / "data_quality_report.csv", index=False)
    if not dense_summary.empty:
        dense_summary.to_csv(output / "backtest_dense_summary.csv", index=False)

    plot_series(series, figures)
    plot_seasonality(series, figures)
    plot_holdout(holdout, figures)
    plot_future(series, future, figures)
    plot_diagnostics(fitted, figures)
    plot_backtest(backtest, figures)

    sarimax_spec = model_spec(len(series) - args.holdout, args.no_seasonal)
    manifest = {
        "run_id": run_id, "status": "SUCCEEDED",
        "input_path": str(args.input.resolve()), "output_path": str(output),
        "source_period": [str(series.index.min()), str(series.index.max())],
        "observations": len(series), "holdout_months": args.holdout,
        "forecast_horizon_months": args.horizon, "model": MODEL_NAME,
        "components": spec["components"],
        "order": list(spec["order"]), "seasonal_order": list(spec["seasonal_order"]),
        "comparison_sarimax": {"evaluated": bool(HAS_SM and with_sarimax),
                               "order": list(sarimax_spec["order"]),
                               "seasonal_order": list(sarimax_spec["seasonal_order"])},
        "suspect_months": SUSPECT_MONTHS, "watch_months": WATCH_MONTHS, "dropped_cols": LEAKY_COLS,
        "econ_features": ECON,
        "warning": ("Prediction intervals are empirical (quantiles of dense rolling-backtest errors, horizons "
                    ">12 months reuse the h7-12 distribution) and are not independently calibrated. Weather is "
                    "same-month climatology, religious calendar is estimated, population/GDP are trend projections."),
        "note": "The final holdout is excluded from backtest tuning. Suspect months are excluded from training and scoring.",
        "created_utc": datetime.now(timezone.utc).isoformat(),
    }
    (output / "run_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    LOG.info("Success: %s", run_id)
    LOG.info("CSV and run manifest: %s", output)
    LOG.info("Figures: %s", figures)

    pd.set_option("display.width", 220)
    print("\nData quality:\n", quality.to_string(index=False))
    if not dense_summary.empty:
        print("\nDense backtest (all horizons):\n",
              dense_summary[dense_summary.horizon == "tous"].drop(columns="horizon").round(2).to_string(index=False))
    print("\nFinal holdout metrics (forecast_metrics.csv):\n", ref_metrics.drop(columns=["run_id"]).to_string(index=False))
    print("\nFinal holdout metrics (detailed, incl. MSE):\n", metrics.drop(columns=["run_id"]).round(3).to_string(index=False))

    if args.predict_month:
        row = future[future["month"] == args.predict_month]
        print(f"\nPrediction for {args.predict_month}:")
        print(row.drop(columns=["run_id", "dataset_version", "model_version", "status"]).round(2).to_string(index=False)
              if not row.empty else f"Month out of range ({future.month.iloc[0]} -> {future.month.iloc[-1]}).")


if __name__ == "__main__":
    try:
        main()
    except (FileNotFoundError, ValueError) as exc:
        LOG.error("M1 input/configuration error: %s", exc)
        raise SystemExit(1) from exc