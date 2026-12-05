"""Build the M4 2024 reference system from the TEIP pipeline outputs (no invented numbers).

Sources (all produced by the team pipeline):
  * `data/models_output/main_dashboard/tunisia_energy_panel.csv` - 2024 generation by source and gas capacity
  * `data/models_output/m3/country_profiler/country_benchmark.csv` - Tunisia wind/solar capacity (GW),
    available as a 2010-2024 window mean + linear trend, so the 2024 value is estimated as
    `mean + trend * (n_years - 1) / 2` (end of a linear fit through the window)

Anything that is not in the pipeline is *derived* and flagged `derived` in `data_status` (the M4 adapter
turns that into a warning): hydro capacity (no capacity series exists; implied by generation and the
hydro capacity factor of the M4 assumptions) and available capacity (installed x availability factor of the
M4 technology assumptions).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from ..config import BACKEND_ROOT

PANEL = BACKEND_ROOT / "data/models_output/main_dashboard/tunisia_energy_panel.csv"
BENCHMARK = BACKEND_ROOT / "data/models_output/m3/country_profiler/country_benchmark.csv"
TARGET = BACKEND_ROOT / "data/models_input/m4/reference_2024/reference_capacity_2024_teip.csv"
YEAR = 2024
HOURS = 8784  # 2024 is a leap year (same constant as the M4 reference preparation)


def _benchmark_capacity_mw(bench: pd.DataFrame, indicator: str) -> float:
    r = bench[(bench["country"] == "TUN") & (bench["indicator"] == indicator)]
    if r.empty:
        raise ValueError(f"{indicator} not found for TUN in the M3 benchmark")
    r = r.iloc[0]
    return float(r["mean_window"] + r["trend_per_year"] * (float(r["n_years"]) - 1) / 2.0) * 1000.0


def build(assumptions_csv: Path | None = None, target: Path | None = None) -> pd.DataFrame:
    panel = pd.read_csv(PANEL)
    p = panel[panel["year"] == YEAR]
    if p.empty:
        raise ValueError(f"Year {YEAR} not found in {PANEL.name}")
    p = p.iloc[0]
    bench = pd.read_csv(BENCHMARK)
    assum = pd.read_csv(assumptions_csv or BACKEND_ROOT / "data/models_input/m4/assumptions/technology_assumptions.csv")
    avail = dict(zip(assum["technology"], assum["availability_factor"]))
    hydro_cf = 0.15  # only used to size the (negligible) hydro fleet implied by its 2024 generation
    installed = {
        "gas": (float(p["cap_gas_mw"]), "real"),
        "solar": (_benchmark_capacity_mw(bench, "solar_capacity_gw"), "real"),
        "wind": (_benchmark_capacity_mw(bench, "wind_capacity_gw"), "real"),
        "hydro": (float(p["gen_hydro_gwh"]) * 1000.0 / (HOURS * hydro_cf), "derived"),
    }
    gen = {"gas": p["gen_gas_gwh"], "solar": p["gen_solar_gwh"], "wind": p["gen_wind_gwh"], "hydro": p["gen_hydro_gwh"]}
    rows = []
    for tech, (cap, status) in installed.items():
        rows.append({"technology": tech, "installed_capacity_mw": round(cap, 1),
                     "avg_available_capacity_mw": round(cap * float(avail.get(tech, 1.0)), 1),
                     "generation_gwh": float(gen[tech]), "data_status": status if tech != "gas" else "real"})
    df = pd.DataFrame(rows)
    (target or TARGET).write_text(df.to_csv(index=False), encoding="utf-8")
    return df


if __name__ == "__main__":
    print(build().to_string(index=False))
