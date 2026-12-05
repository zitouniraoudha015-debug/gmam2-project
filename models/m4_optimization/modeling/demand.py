"""Demand pathway construction for a scenario.

Monthly demand for each planning month comes from (in this order):
1. M1 forecasts (column chosen by `demand.basis`: point forecast or interval bound);
2. M4 extrapolation for years after the last complete M1 forecast year:
       D[y, m] = D[y_last, m] x (1 + g) ** (y - y_last)
   with g = `extrapolation_growth_pct` or, if not set, the CAGR of the last 3 complete
   M1 forecast years. The monthly profile of the last M1 year is kept.

Then scenario adjustments are applied:
       D_adj[y, m] = D[y, m] x multiplier x (1 - s x (y - y0 + 1) / (yN - y0 + 1))
where s = efficiency savings reached in the final year (linear ramp).

Every month is labelled with its source so forecasts are never confused with
measurements, and M4 extrapolations are never presented as M1 output.
"""
from __future__ import annotations

import pandas as pd

from ..data_integration.adapters import DemandForecastData
from ..data_integration.prepare_demand import hours_in_month
from ..scenarios.schema import ScenarioConfig


class DemandPathwayError(ValueError):
    pass


def _cagr(annual: pd.Series, years: int = 3) -> float | None:
    """CAGR over `years` intervals, or None when the series is too short to estimate a trend.

    A single year-over-year change (partly observed, partly forecast) is not a trend: the previous
    version silently used one interval and labelled it a 3-year CAGR, which turned a -1.1 % wobble
    into a 14-year decline of demand.
    """
    s = annual.sort_index()
    if len(s) < years + 1:
        return None
    return float((s.iloc[-1] / s.iloc[-1 - years]) ** (1 / years) - 1)


def build_demand_pathway(demand: DemandForecastData, scenario: ScenarioConfig,
                         fallback_growth_pct: float | None = None) -> tuple[pd.DataFrame, dict]:
    basis = scenario.demand.basis
    col = "forecast_gwh" if basis == "forecast" else basis
    m = demand.monthly
    if basis != "forecast" and not demand.has_intervals:
        raise DemandPathwayError(f"Demand basis '{basis}' requires M1 prediction intervals, which are not available.")
    fc = m[m["is_forecast"]].copy()
    full_years = demand.forecast_years()
    if not full_years:
        raise DemandPathwayError("M1 data contains no complete forecast year (12 months).")
    y0, yN = scenario.start_year, scenario.end_year
    first_fc, last_fc = min(full_years), max(full_years)
    if y0 < first_fc:
        raise DemandPathwayError(
            f"Planning start {y0} precedes the first complete M1 forecast year {first_fc}.")
    gaps = [y for y in range(y0, min(yN, last_fc) + 1) if y not in full_years]
    if gaps:
        raise DemandPathwayError(f"M1 forecasts have missing months in planning year(s) {gaps}.")

    annual = fc[fc["year"].isin(full_years)].groupby("year")["forecast_gwh"].sum()
    if scenario.demand.extrapolation_growth_pct is not None:
        growth, growth_source = scenario.demand.extrapolation_growth_pct / 100.0, "scenario"
    elif (trend := _cagr(annual)) is not None:
        growth, growth_source = trend, "CAGR of last 3 complete M1 forecast years"
    elif fallback_growth_pct is not None:
        growth, growth_source = fallback_growth_pct / 100.0, "default_demand_growth_pct (system_parameters.yml)"
    else:
        raise DemandPathwayError(
            "Cannot extrapolate demand beyond the M1 horizon: M1 has fewer than 4 complete forecast years and no "
            "growth was given. Set demand.extrapolation_growth_pct in the scenario or default_demand_growth_pct "
            "in system_parameters.yml.")
    last = fc[fc["year"] == last_fc].set_index("month_num")
    # M1 publishes prediction intervals only for some months (none for observed months, and none for the end of
    # the horizon in the real file). A scenario that asks for an interval bound must not receive NaN: observed
    # months use the observed value, missing bounds use the mean bound/point ratio of the months that have one,
    # and the scenario metadata says so.
    if basis == "forecast":
        mean_ratio = 1.0
    else:
        genuine = fc["m1_kind"].ne("observed") if "m1_kind" in fc.columns else pd.Series(True, index=fc.index)
        ok = fc[col].notna() & (fc["forecast_gwh"] > 0) & genuine
        if not ok.any():
            raise DemandPathwayError(
                f"Demand basis '{basis}' needs M1 prediction intervals for forecast months, but the M1 file has "
                f"none (observed months carry no interval). Re-run M1 with intervals, or use the 'forecast' basis.")
        mean_ratio = float((fc.loc[ok, col] / fc.loc[ok, "forecast_gwh"]).mean())
    imputed: list[str] = []

    rows = []
    for y in range(y0, yN + 1):
        for mo in range(1, 13):
            if y <= last_fc:
                r = fc[(fc["year"] == y) & (fc["month_num"] == mo)].iloc[0]
                point = float(r["forecast_gwh"])
                src = "M1_observed" if r.get("m1_kind") == "observed" else "M1_forecast"
                if pd.notna(r[col]):
                    base = float(r[col])
                elif src == "M1_observed":
                    base = point
                else:
                    base = point * mean_ratio
                    imputed.append(f"{y}-{mo:02d}")
            else:
                point = float(last.loc[mo, "forecast_gwh"]) * (1 + growth) ** (y - last_fc)
                lv = last.loc[mo, col]
                ratio = float(lv) / float(last.loc[mo, "forecast_gwh"]) if pd.notna(lv) else mean_ratio
                base = point * ratio
                src = "M4_extrapolation"
            ramp = (y - y0 + 1) / (yN - y0 + 1)
            eff = 1 - scenario.demand.efficiency_savings_pct_by_end / 100.0 * ramp
            demand_gwh = base * scenario.demand.demand_multiplier * eff
            h = hours_in_month(y, mo)
            rows.append({
                "year": y, "month": mo, "hours": h, "m1_point_forecast_gwh": round(point, 3),
                "basis_gwh": round(base, 3), "efficiency_factor": round(eff, 5),
                "demand_gwh": demand_gwh, "average_demand_mw": demand_gwh * 1000 / h, "source": src,
            })
    df = pd.DataFrame(rows)
    if df["demand_gwh"].isna().any():
        raise DemandPathwayError("The demand pathway contains missing values; check the M1 forecast file.")
    meta = {
        "interval_bound_imputed": bool(imputed),
        "interval_ratio_used": round(mean_ratio, 4) if basis != "forecast" else None,
        "interval_imputed_months": imputed,
        "basis": basis,
        "m1_full_forecast_years": [first_fc, last_fc],
        "extrapolated_years": sorted({int(y) for y in df.loc[df["source"] == "M4_extrapolation", "year"]}),
        "extrapolation_growth_pct": round(growth * 100, 3),
        "extrapolation_growth_source": growth_source,
        "efficiency_savings_pct_by_end": scenario.demand.efficiency_savings_pct_by_end,
        "demand_multiplier": scenario.demand.demand_multiplier,
    }
    return df, meta
