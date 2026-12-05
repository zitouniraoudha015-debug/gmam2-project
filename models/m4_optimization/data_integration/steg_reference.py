"""Build the 2024 reference fleet from the STEG annual report (observed capacity and generation by technology).

Scope = the grid the M1 demand describes: STEG plants, independent producers and the non-STEG renewable plants
under authorisation or concession. Behind-the-meter (self-consumption) PV is NOT in STEG's national statistics and
is therefore outside both this fleet and the M1 series.

    python -m models.m4_optimization.data_integration.steg_reference
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from ..config import BACKEND_ROOT
from .steg_extract import load

TARGET = BACKEND_ROOT / "data/models_input/m4/reference_2024/reference_capacity_2024_steg.csv"
ASSUMPTIONS = BACKEND_ROOT / "data/models_input/m4/assumptions/technology_assumptions.csv"
YEAR = 2024


def build(target: Path | None = TARGET) -> pd.DataFrame:
    r = load().loc[YEAR]
    avail = dict(pd.read_csv(ASSUMPTIONS).set_index("technology")["availability_factor"])
    cap = {
        "gas": r.cap_combined_cycle_mw + r.cap_gas_turbine_mw + r.cap_steam_mw,
        "solar": r.cap_solar_steg_mw + r.cap_solar_authorisation_mw + r.cap_solar_concession_mw,
        "wind": r.cap_wind_mw,
        "hydro": r.cap_hydro_mw,
    }
    gen = {
        "gas": r.gen_combined_cycle_gwh + r.gen_gas_turbine_gwh + r.gen_steam_gwh,
        "solar": r.gen_solar_steg_gwh + r.gen_solar_ipp_gwh,
        "wind": r.gen_wind_gwh,
        "hydro": r.gen_hydro_gwh,
    }
    rows = [{"technology": t, "installed_capacity_mw": round(float(cap[t]), 1),
             "avg_available_capacity_mw": round(float(cap[t]) * float(avail.get(t, 1.0)), 1),
             "generation_gwh": round(float(gen[t]), 1), "data_status": "real"} for t in cap]
    df = pd.DataFrame(rows)
    if target is not None:
        target.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(target, index=False)
    return df


if __name__ == "__main__":
    print(build().to_string(index=False))
