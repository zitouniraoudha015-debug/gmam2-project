"""Extract the STEG annual-report facts M4 needs from the cleaned `observations.csv` (STEG reports 2005-2025).

Each fact is selected by an exact criteria pattern, a unit and a year, and must match exactly one row: a
renamed or duplicated criterion fails loudly instead of silently changing a model input. The output keeps the
original criterion and source string of every row, so each M4 value can be traced to a report page.

    python -m models.m4_optimization.data_integration.steg_extract path/to/observations.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from ..config import BACKEND_ROOT

TARGET = BACKEND_ROOT / "data/models_input/m4/steg/steg_observed.csv"
Y2 = (2024, 2025)
# key, regex on the full criteria text, unit, years
SPEC: list[tuple[str, str, str, tuple[int, ...]]] = [
    # installed capacity (MW)
    ("cap_combined_cycle_mw", r"^Installed capacity — STEG — Cycles Combinés", "MW", Y2),
    ("cap_gas_turbine_mw", r"^Installed capacity — STEG — Turbines à Combustion", "MW", Y2),
    ("cap_steam_mw", r"^Installed capacity — STEG — Turbines à Vapeur", "MW", Y2),
    ("cap_wind_mw", r"^Installed capacity — STEG — Eolienne", "MW", Y2),
    ("cap_hydro_mw", r"^Installed capacity — STEG — Hydraulique", "MW", Y2),
    ("cap_solar_steg_mw", r"^Installed capacity — STEG — Solaire photovoltaïque", "MW", Y2),
    ("cap_solar_authorisation_mw", r"^Installed capacity — HORS - STEG — Centrales d'énergies renouvelables sous le régime des autorisation", "MW", Y2),
    ("cap_solar_concession_mw", r"^Installed capacity — HORS - STEG — Centrales d'énergies renouvelables sous le régime des concessions", "MW", Y2),
    ("cap_total_mw", r"^Installed capacity — PUISSANCE GLOBALE — Total$", "MW", Y2),
    # generation (GWh) and fuel (ktep)
    ("gen_combined_cycle_gwh", r"^Electricity generation — Cycles Combinés$", "GWh", Y2),
    ("gen_gas_turbine_gwh", r"^Electricity generation — Turbines à combustion$", "GWh", Y2),
    ("gen_steam_gwh", r"^Electricity generation — Turbines à Vapeur$", "GWh", Y2),
    ("gen_wind_gwh", r"^Electricity generation — Eolien$", "GWh", Y2),
    ("gen_hydro_gwh", r"^Electricity generation — Hydraulique$", "GWh", Y2),
    ("gen_solar_steg_gwh", r"^Electricity generation — Solaire photovoltaïque$", "GWh", Y2),
    ("gen_solar_ipp_gwh", r"^Electricity generation — IPP solaire$", "GWh", Y2),
    ("gen_national_gwh", r"^Electricity generation — Total National$", "GWh", Y2),
    ("fuel_gas_ktep", r"^Electricity generation — Gaz Naturel$", "ktep", Y2),
    ("fuel_gasoil_ktep", r"^Electricity generation — Gas-oil$", "ktep", Y2),
    # network energy balance (GWh)
    ("grid_injection_gwh", r"^Electricity balance — L.énergie nationale injectée dans le réseau HT — Total$", "GWh", (2019, 2020, 2024, 2025)),
    ("national_production_gwh", r"^Electricity balance — Production nationale — Subtotal$", "GWh", Y2),
    ("import_algeria_gwh", r"^Electricity balance — Echanges \+ Achats SONELGAZ$", "GWh", Y2),
    ("import_libya_gwh", r"^Electricity balance — Echanges \+ Achats GECOL$", "GWh", Y2),
    ("td_losses_gwh", r"^Electricity balance — ELECTRICITE DISTRIBUEE — 2- PERTES TOTALES", "GWh", (2025,)),
    ("billed_consumption_gwh", r"^Electricity balance — ELECTRICITE DISTRIBUEE — 1\.1 Consommation nationale — 1-CONSOMMATION FACTUREE > 1\.1 Consom", "GWh", (2025,)),
    # peak demand (MW)
    ("peak_mw", r"^Electricity peak demand — Pointe électricité$", "MW", (2021, 2022, 2023, 2024, 2025)),
]


def extract(observations: Path) -> pd.DataFrame:
    obs = pd.read_csv(observations)
    obs["y"] = pd.to_numeric(obs["year"], errors="coerce")
    rows = []
    for key, pattern, unit, years in SPEC:
        for year in years:
            hit = obs[(obs["y"] == year) & (obs["unit"] == unit) & obs["criteria"].str.contains(pattern, regex=True)]
            if len(hit) != 1:
                raise ValueError(f"{key} {year}: expected exactly one match for {pattern!r}, found {len(hit)}")
            r = hit.iloc[0]
            rows.append({"key": key, "year": year, "value": float(r["value"]), "unit": unit,
                         "criteria": r["criteria"], "source": r["source"]})
    return pd.DataFrame(rows)


def load(path: Path = TARGET) -> pd.DataFrame:
    """Curated STEG facts as a (key, year) -> value table."""
    return pd.read_csv(path).pivot(index="year", columns="key", values="value")


def main() -> None:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("observations.csv")
    df = extract(src)
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(TARGET, index=False)
    print(f"{len(df)} facts written to {TARGET}")


if __name__ == "__main__":
    main()
