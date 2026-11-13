"""Compute the six KPIs for every year 2000-2025.

Input : data/processed/tunisia_energy_panel.csv, data/processed/peers_carbon_intensity.csv
Output: data/processed/kpis_annual.csv      (one row per year, six KPI columns)
        data/processed/kpi_summary.json     (definitions + values, used by the dashboard)
"""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "data/models_output/main_dashboard"
HOURS = 8760

# polarity: which direction is an improvement for the system ("up" / "down")
KPI_META = [
    dict(id="import_dependence", name="Import dependence", unit="%", decimals=1, better="down",
         formula="(demand - domestic generation) / demand",
         question="How much of the electricity Tunisia uses has to be imported?",
         reading="Near zero until 2019, a net export in 2020, then about 10% since 2021. Generation has been flat while demand kept growing.",
         why="Security of supply. Imports expose the system to neighbours' availability and prices."),
    dict(id="gas_fleet_utilisation", name="Gas fleet utilisation", unit="%", decimals=1, better="up",
         formula="gas generation / (gas capacity x 8,760 h)",
         question="How much of the gas fleet's maximum yearly output is actually produced?",
         reading="Gas capacity grew from 1,420 to 5,450 MW since 2000, but gas output grew far less, so the idle share keeps rising. The data does not say why.",
         why="Asset productivity. Low values mean capacity is paid for but not delivering energy."),
    dict(id="load_factor", name="System load factor", unit="%", decimals=1, better="up",
         formula="annual demand / (peak demand x 8,760 h)",
         question="How evenly is the grid used across the year?",
         reading="Darker cells are higher. Values fall over the period: the summer peak grows faster than average demand, so the grid is sized for fewer, higher hours.",
         why="Grid efficiency. A falling value means the peak grows faster than average use, so more capacity serves fewer hours."),
    dict(id="electricity_intensity", name="Electricity intensity", unit="kWh per $1,000 GDP", decimals=0, better="down",
         formula="demand / GDP (constant 2015 US$)",
         question="How much electricity does each unit of economic output need?",
         reading="Each dot is a year. Points above the dashed line use more electricity per dollar of GDP than in 2000; the path sits above it in every year since 2011.",
         why="Economy-wide efficiency. Rising intensity means electricity use outgrows the economy."),
    dict(id="carbon_intensity", name="Carbon intensity of power", unit="g CO2 per kWh", decimals=0, better="down",
         formula="power-sector CO2 / electricity generated (Ember)",
         question="How much CO2 does each kWh of electricity emit?",
         reading="Mid-table among 13 countries and far above Spain and Italy. Each country is shown for its latest available year (2024 or 2025).",
         why="Climate impact per unit of electricity, independent of how much is used."),
    dict(id="renewables_share", name="Renewables share", unit="%", decimals=1, better="up",
         formula="(wind + solar + hydro + bio + other renewables) / generation",
         question="How much of domestic generation is renewable?",
         reading="Hydro made up most of the small 2000 share. Solar and wind now supply almost all of it.",
         why="Pace of the energy transition and exposure to fuel prices."),
]


CHARTS = {"import_dependence": "bars", "gas_fleet_utilisation": "stackarea", "load_factor": "heatmap",
          "electricity_intensity": "connected", "carbon_intensity": "rank", "renewables_share": "stackcols"}


def compute(p: pd.DataFrame) -> pd.DataFrame:
    k = pd.DataFrame(index=p.index)
    k["import_dependence"] = (p.demand_gwh - p.generation_gwh) / p.demand_gwh * 100
    k["gas_fleet_utilisation"] = p.gen_gas_gwh / (p.cap_gas_mw * HOURS / 1000) * 100
    k["load_factor"] = p.demand_gwh / (p.steg_peak_mw * HOURS / 1000) * 100
    k["electricity_intensity"] = p.demand_gwh * 1e6 / (p.gdp_bn_usd_2015 * 1e9 / 1000)
    k["carbon_intensity"] = p.co2_intensity_g_kwh
    k["renewables_share"] = p.renewables_gwh / p.generation_gwh * 100
    return k.round(2)


def extras(p: pd.DataFrame, peers: pd.DataFrame) -> dict:
    """Extra series needed by the non-line charts."""
    share = lambda c: (p[c] / p.generation_gwh * 100).round(3).tolist()
    return {
        "intensity_path": {"gdp_bn_usd": p.gdp_bn_usd_2015.round(3).tolist(), "demand_twh": (p.demand_gwh / 1000).round(3).tolist()},
        "renewable_sources": {"Solar": share("gen_solar_gwh"), "Wind": share("gen_wind_gwh"),
                              "Hydro": share("gen_hydro_gwh"), "Bio and other": share("gen_bio_other_gwh")},
        "peers": [{"name": r.country_name, "year": int(r.year), "value": float(r.value)} for r in peers.itertuples()],
    }


def summarise(k: pd.DataFrame, ex: dict) -> dict:
    out = []
    for m in KPI_META:
        s = k[m["id"]]
        first, last, five = s.iloc[0], s.iloc[-1], s.iloc[-6]
        is_pct = m["unit"] == "%"
        chg = lambda a, b: round(b - a, 2) if is_pct else round((b / a - 1) * 100, 1) if a else None
        out.append({**m, "chart": CHARTS[m["id"]], "first_year": int(k.index[0]), "last_year": int(k.index[-1]),
                    "first": float(first), "latest": float(last), "five_years_ago": float(five),
                    "change_total": chg(first, last), "change_5y": chg(five, last),
                    "change_unit": "pts" if is_pct else "%", "values": [float(v) for v in s]})
    return {"years": [int(y) for y in k.index], "kpis": out, "extras": ex}


if __name__ == "__main__":
    panel = pd.read_csv(PROC / "tunisia_energy_panel.csv", index_col="year")
    peers = pd.read_csv(PROC / "peers_carbon_intensity.csv")
    kpis = compute(panel)
    kpis.to_csv(PROC / "kpis_annual.csv")
    (PROC / "kpi_summary.json").write_text(json.dumps(summarise(kpis, extras(panel, peers)), indent=1))
    print(kpis.iloc[[0, 10, 20, -1]].to_string())
