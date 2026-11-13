"""Build the annual Tunisia electricity panel (2000-2025) from the raw files.

Input : data/raw/*.csv, data/external/steg_peak_demand.csv
Output: data/processed/tunisia_energy_panel.csv     (one row per year, no skipped years)
        data/processed/peers_carbon_intensity.csv   (latest year per country)
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW, EXT, OUT = ROOT / "data/main_dashboard/raw", ROOT / "data/main_dashboard/external", ROOT / "data/models_output/main_dashboard"
YEARS = range(2000, 2026)
RENEWABLES = ["wind", "solar", "hydro", "bioenergy", "other_renewables"]


def ember_mix(mix: pd.DataFrame, indicator: str) -> pd.DataFrame:
    """Annual Ember values by technology, one column per technology."""
    a = mix[(mix.frequency == "annual") & (mix.indicator == indicator)].copy()
    a["year"] = a.period.astype(int)
    return a.pivot_table(index="year", columns="technology", values="value", aggfunc="sum")


def annual_series(en: pd.DataFrame, source: str, indicator: str) -> pd.Series:
    e = en[(en.frequency == "annual") & (en.source_id == source) & (en.indicator == indicator)].copy()
    e["year"] = e.period.astype(str).str[:4].astype(int)
    return e.groupby("year").value.sum(min_count=1)


def build() -> pd.DataFrame:
    mix = pd.read_csv(RAW / "electricity_mix.csv")
    en = pd.read_csv(RAW / "energy_tunisia.csv")
    mac = pd.read_csv(RAW / "macro_tunisia.csv")
    peak = pd.read_csv(EXT / "steg_peak_demand.csv").set_index("year").peak_mw

    gen, cap = ember_mix(mix, "electricity_generation"), ember_mix(mix, "installed_capacity")
    macro = lambda k: mac[mac.indicator == k].assign(period=lambda d: d.period.astype(str).str[:4].astype(int)).set_index("period").value

    p = pd.DataFrame(index=pd.Index(YEARS, name="year"))
    p["demand_gwh"] = annual_series(en, "ember_yearly", "electricity_demand")
    p["generation_gwh"] = annual_series(en, "ember_yearly", "electricity_generation")
    p["gen_gas_gwh"] = gen["gas"]
    p["renewables_gwh"] = gen[RENEWABLES].sum(axis=1, min_count=1)
    p["gen_wind_gwh"], p["gen_solar_gwh"], p["gen_hydro_gwh"] = gen["wind"], gen["solar"], gen["hydro"]
    p["gen_bio_other_gwh"] = gen[["bioenergy", "other_renewables"]].sum(axis=1, min_count=1)
    p["cap_gas_mw"] = cap["gas"]
    p["co2_intensity_g_kwh"] = annual_series(en, "ember_yearly", "power_co2_intensity")
    p["population_m"] = macro("population") / 1e6
    p["gdp_bn_usd_2015"] = macro("gdp_constant_usd") / 1e9
    p["steg_peak_mw"] = peak
    return p.round(4)


def build_peers() -> pd.DataFrame:
    """Latest available power-sector carbon intensity for Tunisia and its 12 comparator countries."""
    ce = pd.read_csv(RAW / "countries_energy.csv")
    ref = pd.read_csv(RAW / "countries_reference.csv")[["country", "country_name"]]
    c = ce[ce.indicator == "power_co2_intensity"].merge(ref, on="country")
    latest = c.sort_values("year").groupby("country_name").tail(1)
    return latest[["country_name", "year", "value"]].sort_values("value").round(1).reset_index(drop=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    peers = build_peers()
    peers.to_csv(OUT / "peers_carbon_intensity.csv", index=False)
    print(f"peers: {len(peers)} countries -> data/processed/peers_carbon_intensity.csv")
    panel = build()
    panel.to_csv(OUT / "tunisia_energy_panel.csv")
    print(f"panel: {panel.shape[0]} years x {panel.shape[1]} columns -> data/processed/tunisia_energy_panel.csv")
    print("missing values per column:", panel.isna().sum().to_dict())
