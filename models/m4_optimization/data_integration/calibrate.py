"""Calibrate M4 system parameters against the STEG annual report and back-test the model on 2025.

Scope facts established from the report (see steg_observed.csv for the source row of every number):

* The M1 demand series is DOMESTIC GENERATION (STEG + independent producers): it is within 1.2 % of STEG's
  "production nationale" in 2024 and 2025. It excludes imports.
* What the system must supply is the energy injected into the grid: domestic generation + imports
  (Algeria, Libya). Network losses (19 % of injected energy in 2025) are inside that figure.
* Gas is 99.8 % of STEG generation; its fuel use (ktep) gives the heat rate and, with the IPCC default factor
  for natural gas, the emission factor.

Derived values (stored in ``system_parameters.yml`` / ``technology_assumptions.csv``; a test fails if they drift):

    network_loss_factor      mean(grid injection / M1 demand) - 1       (M1 -> energy the grid must be fed)
    gas emission factor      fuel ktep x 11.63 MWh/ktep x 56.1 t/TJ / gas generation
    peak_to_average_ratio    STEG peak / max monthly average MW of the supply requirement
    default_max_import_share mean(imports / grid injection)

Usage (repository root)::

    python -m models.m4_optimization.data_integration.calibrate
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from ..config import BACKEND_ROOT
from .steg_extract import load

M1_MASTER = BACKEND_ROOT / "data/models_input/m1/master_monthly.csv"
PANEL = BACKEND_ROOT / "data/models_output/main_dashboard/tunisia_energy_panel.csv"
REPORT = BACKEND_ROOT / "data/models_output/m4/calibration_report.json"
WINDOW = (2024, 2025)  # years for which STEG publishes capacity, generation, fuel and the energy balance
MWH_PER_KTEP = 11.63  # 1 tep = 41.868 GJ
NG_EF_T_PER_TJ = 56.1  # IPCC 2006 default CO2 emission factor of natural gas (external constant)
GJ_PER_MWH = 3.6


def _m1() -> tuple[pd.Series, pd.DataFrame]:
    m1 = pd.read_csv(M1_MASTER)
    m1["avg_mw"] = m1["demand_gwh"] * 1000.0 / (m1["days_in_month"] * 24.0)
    return m1.groupby("year")["demand_gwh"].sum(), m1


def _gas_gwh(r: pd.Series) -> float:
    return float(r.gen_combined_cycle_gwh + r.gen_gas_turbine_gwh + r.gen_steam_gwh)


def _cagr(first: float, last: float, years: int) -> float:
    return (last / first) ** (1.0 / years) - 1.0


def derive(window: tuple[int, ...] = WINDOW) -> dict:
    t = load()
    m1_annual, m1 = _m1()
    w = list(window)

    scope_gap = {int(y): round(float(m1_annual[y] / t.loc[y].national_production_gwh - 1) * 100, 1) for y in w}
    ratio = {y: float(t.loc[y].grid_injection_gwh / m1_annual[y]) for y in w}
    loss = sum(ratio.values()) / len(w) - 1.0

    ef, eff = {}, {}
    for y in w:
        r = t.loc[y]
        thermal_mwh = float(r.fuel_gas_ktep) * MWH_PER_KTEP * 1000.0
        eff[y] = _gas_gwh(r) * 1000.0 / thermal_mwh
        ef[y] = NG_EF_T_PER_TJ * GJ_PER_MWH / 1000.0 * thermal_mwh / (_gas_gwh(r) * 1000.0)

    peaks = {}
    for y in w:
        max_avg_mw = float(m1.loc[m1["year"] == y, "avg_mw"].max()) * (1.0 + loss)
        peaks[y] = float(t.loc[y].peak_mw) / max_avg_mw

    imports = {y: float((t.loc[y].import_algeria_gwh + t.loc[y].import_libya_gwh) / t.loc[y].grid_injection_gwh) for y in w}
    panel = pd.read_csv(PANEL).set_index("year")
    return {
        "window_years": w,
        "m1_scope_check": {
            "meaning": "M1 annual demand vs STEG national production (domestic generation, no imports)",
            "gap_pct_by_year": scope_gap,
        },
        "network_loss_factor": {
            "value": round(loss, 3),
            "meaning": "mean(grid injection / M1) - 1. M1 is domestic generation; the grid must be fed with "
                       "generation + imports, and network losses (19 % of injection in 2025) are inside that figure.",
            "ratio_by_year": {y: round(v, 3) for y, v in ratio.items()},
        },
        "gas_emission_factor_t_per_mwh": {
            "value": round(sum(ef.values()) / len(ef), 3),
            "by_year": {y: round(v, 3) for y, v in ef.items()},
            "gas_efficiency_by_year": {y: round(v, 3) for y, v in eff.items()},
            "meaning": "gas fuel (ktep x 11.63 MWh/ktep) x IPCC 56.1 t/TJ / gas generation (CC + GT + steam)",
        },
        "peak_to_average_ratio": {
            "value": round(sum(peaks.values()) / len(peaks), 2),
            "by_year": {y: round(v, 3) for y, v in peaks.items()},
            "meaning": "STEG peak (MW) / max monthly average of the supply requirement (M1 x (1 + loss factor))",
        },
        "default_max_import_share": {
            "value": round(sum(imports.values()) / len(imports), 2),
            "by_year": {y: round(v, 3) for y, v in imports.items()},
            "meaning": "mean(imports from Algeria + Libya / grid injection)",
        },
        "demand_growth_reference_pct": {
            "steg_grid_injection_2019_2025": round(_cagr(t.loc[2019].grid_injection_gwh, t.loc[2025].grid_injection_gwh, 6) * 100, 2),
            "steg_peak_2021_2025": round(_cagr(t.loc[2021].peak_mw, t.loc[2025].peak_mw, 4) * 100, 2),
            "m1_master_2020_2025": round(_cagr(m1_annual.loc[2020], m1_annual.loc[2025], 5) * 100, 2),
            "panel_demand_2019_2025": round(_cagr(panel.loc[2019, "demand_gwh"], panel.loc[2025, "demand_gwh"], 6) * 100, 2),
            "note": "Planning growth is a choice: default_demand_growth_pct uses the STEG grid-injection trend; run "
                    "low/central/high sensitivities.",
        },
    }


def backcast(year: int = 2025) -> dict:
    """Existing fleet, observed demand, no new investment: compare with what STEG reports for `year`."""
    from ..modeling.simulation import simulate
    from ..modeling.system import build_system_inputs
    from ..scenarios.predefined import predefined_scenarios
    from .repository import load_inputs

    t = load().loc[year]
    sc = predefined_scenarios()["reference"].model_copy(update={"start_year": year})
    inp = build_system_inputs(load_inputs(), sc)
    # Calibration test, not a forecast test: drive the model with the OBSERVED M1 demand of `year`, so the
    # comparison does not depend on how far the M1 forecast file is from what happened.
    _, m1 = _m1()
    yr = m1[m1["year"] == year]
    obs = pd.Series(yr["demand_gwh"].values, index=[int(str(x)[-2:]) for x in yr["month"]])
    planning_gwh = sum(inp.demand_gwh[(year, m)] for m in obs.index)
    old_peak_basis = max(inp.supply_req_gwh[(year, m)] / inp.hours[(year, m)] for m in obs.index)
    for m, gwh in obs.items():
        inp.demand_gwh[(year, m)] = float(gwh)
        inp.supply_req_gwh[(year, m)] = float(gwh) * (1.0 + inp.loss_factor)
    new_peak_basis = max(inp.supply_req_gwh[(year, m)] / inp.hours[(year, m)] for m in obs.index)
    inp.peak_mw[year] *= new_peak_basis / old_peak_basis
    row = next(a for a in simulate(inp)["annual"] if a["year"] == year)
    gen = row["generation_gwh"]
    obs_gas, obs_imp = _gas_gwh(t), float(t.import_algeria_gwh + t.import_libya_gwh)
    obs_vre = {"solar": float(t.gen_solar_steg_gwh + t.gen_solar_ipp_gwh), "wind": float(t.gen_wind_gwh),
               "hydro": float(t.gen_hydro_gwh)}
    obs_em = float(t.fuel_gas_ktep + t.fuel_gasoil_ktep) * 41.868 * NG_EF_T_PER_TJ / 1e6

    def gap(model: float, obs: float) -> float:
        return round((model - obs) / obs * 100, 1)

    model_gas_plus_imports = float(gen["gas"] + row["imports_gwh"])
    return {
        "year": year,
        "fleet": "existing capacity only (no investment), observed M1 demand",
        "m1_planning_vs_observed_pct": round((planning_gwh / float(obs.sum()) - 1) * 100, 1),
        "supply_requirement_gwh": {"model": round(float(row["supply_requirement_gwh"]), 1),
                                    "observed_grid_injection": float(t.grid_injection_gwh),
                                    "gap_pct": gap(float(row["supply_requirement_gwh"]), float(t.grid_injection_gwh))},
        "gas_plus_imports_gwh": {"model": round(model_gas_plus_imports, 1), "observed": round(obs_gas + obs_imp, 1),
                                  "gap_pct": gap(model_gas_plus_imports, obs_gas + obs_imp)},
        "split_gas_vs_imports": {
            "model_gas_gwh": round(float(gen["gas"]), 1), "observed_gas_gwh": round(obs_gas, 1),
            "model_imports_gwh": round(float(row["imports_gwh"]), 1), "observed_imports_gwh": round(obs_imp, 1),
            "note": "The model imports only when it is cheaper than gas; STEG imports every year. The import price "
                    "is still MOCK, so this split is not reproduced until a real purchase price is supplied."},
        "renewables_gwh": {tech: {"model": round(float(gen.get(tech, 0.0)), 1), "observed": round(obs, 1),
                                   "gap_pct": gap(float(gen.get(tech, 0.0)), obs)} for tech, obs in obs_vre.items()},
        "gas_emissions_mt": {"model": round(float(row["emissions_mt"]), 2), "observed_fuel_based": round(obs_em, 2),
                              "gap_pct": gap(float(row["emissions_mt"]), obs_em)},
        "peak_mw": {"model": round(float(row["peak_demand_mw"]), 0), "observed": float(t.peak_mw)},
        "unserved_gwh": round(float(row["unserved_gwh"]), 1),
    }


def report() -> dict:
    return {"derived": derive(), "backcast_2025": backcast(2025)}


def main() -> None:
    rep = report()
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(rep, indent=2), encoding="utf-8")
    print(json.dumps(rep, indent=2))
    print(f"\nreport written to {REPORT}")


if __name__ == "__main__":
    main()
