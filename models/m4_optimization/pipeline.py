"""M4 — Energy transition scenario optimization: read models and CLI entry point.

Python computes (simulation, LP/MILP optimization, LangGraph planning agent); FastAPI exposes
(`backend/app/api/m4_routes.py`); React visualizes. Inputs are read from `data/models_input/m4/`
(declared in `sources.yml`, with MOCK/REAL provenance) and every result is saved as JSON under
`data/models_output/m4/app_runs/`.

CLI (from the repository root):
    py -m models.m4_optimization.pipeline run --scenario reference
    py -m models.m4_optimization.pipeline status
"""
from __future__ import annotations

import argparse
import json

from . import services
from .agent.llm import LLMClient
from .config import get_settings
from .data_integration.quality import data_quality_report
from .data_integration.repository import get_inputs
from .optimization.solver import SolverUnavailableError, get_solver
from .scenarios.schema import OBJECTIVE_LABELS, ScenarioConfig


def status() -> dict:
    """Liveness/readiness of the M4 module (solver, inputs, LLM); never raises."""
    s = get_settings()
    try:
        solver = get_solver()[0]
    except SolverUnavailableError:
        solver = None
    data_ok, data_status, err = True, None, None
    try:
        data_status = get_inputs().overall_status.value
    except Exception as exc:  # report the input problem instead of failing
        data_ok, err = False, str(exc)
    return {"status": "ok" if data_ok and solver else "degraded", "app": s.app_name, "solver": solver,
            "data_loaded": data_ok, "data_status": data_status, "data_error": err,
            "llm_configured": LLMClient().available, "storage": "json-files"}


def scenario_meta() -> dict:
    b = get_inputs()
    return {"objectives": OBJECTIVE_LABELS, "technologies": list(b.assumptions.technologies["technology"]),
            "demand_bases": ["forecast", "lower_80", "upper_80", "lower_95", "upper_95"],
            "methods": ["single", "weighted_sum", "epsilon_constraint", "lexicographic"],
            "reference_year": 2024, "default_horizon": [2027, 2040],
            "m1_forecast_years": b.demand.forecast_years(), "has_intervals": b.demand.has_intervals,
            "defaults": ScenarioConfig(name="Custom scenario").model_dump(mode="json")}


def energy_reference() -> dict:
    r = get_inputs().reference
    return {"reference_year": r.reference_year, "technologies": r.technologies.round(4).to_dict(orient="records"),
            "totals": r.totals, "provenance": r.provenance.to_dict()}


def forecast(start: str | None = None, end: str | None = None) -> dict:
    d = get_inputs().demand
    m = d.monthly
    if start:
        m = m[m["month"] >= start]
    if end:
        m = m[m["month"] <= end]
    return {"provenance": d.provenance.to_dict(), "has_intervals": d.has_intervals,
            "first_forecast_month": d.first_forecast_month, "missing_months": d.missing_months,
            "records": m.astype(object).where(m.notna(), None).to_dict(orient="records")}


def benchmark(indicator: str | None = None) -> dict:
    b = get_inputs().benchmark
    if indicator:
        if indicator not in b.indicators:
            raise KeyError(f"Unknown indicator '{indicator}'. Available: {b.indicators}")
        return {"provenance": b.provenance.to_dict(), "summary": b.indicator_summary(indicator)}
    return {"provenance": b.provenance.to_dict(), "indicators": b.indicators, "tunisia_label": b.tunisia_label,
            "records": b.table.astype(object).where(b.table.notna(), None).to_dict(orient="records")}


def data_sources() -> dict:
    b = get_inputs()
    a = b.assumptions
    return {"overall_status": b.overall_status.value, "provenance": b.provenance_dicts(),
            "quality": data_quality_report(b),
            "assumptions": {
                "currency": a.currency,
                "technologies": a.technologies.to_dict(orient="records"),
                "capacity_factor_profiles": a.cf_profiles,
                "retirements": a.retirements.astype(object).where(a.retirements.notna(), None).to_dict(orient="records"),
                "system_parameters": a.system},
            "integration_note": ("Inputs are declared in data/models_input/m4/sources.yml (path, data_status, "
                                 "dataset_version). M1 is read from data/models_output/m1/forecast_chart.csv.")}


def dashboard() -> dict:
    b = get_inputs()
    ref = b.reference
    techs = ref.technologies
    ef = dict(zip(b.assumptions.technologies["technology"], b.assumptions.technologies["emission_factor_t_per_mwh"]))
    ren = set(b.assumptions.technologies.loc[b.assumptions.technologies["is_renewable"], "technology"])
    gen_total = ref.totals["total_generation_gwh"]
    re_gen = float(techs.loc[techs["technology"].isin(ren), "generation_gwh"].sum())
    gas_gen = float(techs.loc[techs["technology"].str.contains("gas"), "generation_gwh"].sum())
    emissions = float(sum(r["generation_gwh"] * ef.get(r["technology"], 0) / 1000 for _, r in techs.iterrows()))

    m = b.demand.monthly
    fc = m[m["is_forecast"]]
    complete = fc.groupby("year")["month"].count()
    fc = fc[fc["year"].isin(complete[complete == 12].index)]  # partial years would look like demand collapses
    annual = fc.groupby("year").agg(forecast_gwh=("forecast_gwh", "sum"), lower_80=("lower_80", "sum"),
                                    upper_80=("upper_80", "sum"), lower_95=("lower_95", "sum"),
                                    upper_95=("upper_95", "sum"), peak_avg_mw=("average_demand_mw", "max")).round(1)
    obs = m[m["actual_gwh"].notna()]
    obs_n = obs.groupby("year")["month"].count()
    hist = obs[obs["year"].isin(obs_n[obs_n == 12].index)].groupby("year")["actual_gwh"].sum().round(1)
    first_year = int(fc["year"].min()) if len(fc) else None
    monthly_first = fc[fc["year"] == first_year][["month", "forecast_gwh", "lower_80", "upper_80", "average_demand_mw"]]
    quality = data_quality_report(b)

    bench = []
    for ind in b.benchmark.indicators:
        s = b.benchmark.indicator_summary(ind)
        s.pop("countries", None)
        bench.append(s)

    ref_strategy = services.reference_strategy()
    years = sorted(annual.index)
    growth = None
    if len(years) > 1:
        growth = round(100 * ((annual.loc[years[-1], "forecast_gwh"] / annual.loc[years[0], "forecast_gwh"])
                              ** (1 / (years[-1] - years[0])) - 1), 2)
    return {
        "data_status": b.overall_status.value,
        "provenance": b.provenance_dicts(),
        "reference_year": ref.reference_year,
        "reference": {"technologies": techs.round(4).to_dict(orient="records"), "totals": ref.totals},
        "kpis": {
            "installed_capacity_mw": ref.totals["total_installed_capacity_mw"],
            "available_capacity_mw": ref.totals["total_available_capacity_mw"],
            "unavailable_capacity_mw": ref.totals["total_unavailable_capacity_mw"],
            "generation_gwh": gen_total,
            "renewable_share_generation": round(re_gen / gen_total, 4) if gen_total else None,
            "gas_share_generation": round(gas_gen / gen_total, 4) if gen_total else None,
            "emissions_mt": round(emissions, 3),
            "emission_intensity_g_per_kwh": round(emissions * 1e6 / gen_total, 1) if gen_total else None,
            "first_forecast_year": first_year,
            "first_forecast_year_demand_gwh": float(annual.loc[first_year, "forecast_gwh"]) if first_year else None,
            "first_forecast_year_peak_avg_mw": float(annual.loc[first_year, "peak_avg_mw"]) if first_year else None,
            "forecast_cagr_pct": growth,
        },
        "demand": {
            "annual_forecast": [{"year": int(y), **{k: float(v) for k, v in r.items()}} for y, r in annual.iterrows()],
            "annual_actual": [{"year": int(y), "actual_gwh": float(v)} for y, v in hist.items()],
            "first_year_monthly": monthly_first.round(1).to_dict(orient="records"),
            "model_label": str(m["model"].iloc[-1]),
        },
        "benchmark": bench,
        "data_quality": {"n_errors": quality["n_errors"], "n_warnings": quality["n_warnings"],
                         "issues": quality["issues"][:6], "reconciliation_2024": quality["reconciliation_2024"]},
        "recent_runs": services.list_runs(limit=5),
        "approved_reference_strategy": services.strategy_dict(ref_strategy) if ref_strategy else None,
    }


def run_scenario(scenario_id: str) -> dict:
    cfg, sid = services.resolve_scenario(scenario_id, None)
    return services.optimize(cfg, sid, None)


def main() -> None:
    p = argparse.ArgumentParser(description="TEIP M4 scenario optimization")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="optimize one scenario and save the run")
    r.add_argument("--scenario", default="reference", help="predefined scenario id or saved scenario id")
    sub.add_parser("status", help="show module readiness")
    args = p.parse_args()
    if args.cmd == "status":
        print(json.dumps(status(), indent=2))
    else:
        run = run_scenario(args.scenario)
        print(json.dumps({k: run[k] for k in ("id", "status", "feasible", "data_status", "summary")}, indent=2, default=str))


if __name__ == "__main__":
    main()
