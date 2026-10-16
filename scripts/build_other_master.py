"""
Convert the rest of energy_project into the same layout as data/dhia/worldbank
(and Kabil's rapport_* folders): raw/ + master/ + datasets/.

Usage (from the repo root, D:\\gmam2-project):
    python scripts/build_other_master.py --energy-project D:\\energy_project --output data/dhia

Creates, inside --output:
    ember/      Ember yearly electricity data, Tunisia only      (yearly)
    owid/       Our World in Data energy dataset, Tunisia only   (yearly)
    openmeteo/  Open-Meteo weather for Tunisia                   (monthly master, daily kept raw)

Each folder has:
    raw/                  the source data (Tunisia rows only for ember/owid)
    master/               indicators.csv, observations.csv, sources.csv
    datasets/<domain>/    one CSV per indicator
"""
import argparse
import gzip
import re
import shutil
from pathlib import Path

import pandas as pd

OBS_COLUMNS = [
    "observation_id", "report", "indicator_id", "domain", "year", "period_label",
    "period_type", "category", "value", "unit", "index_base_year", "value_kind",
    "validation_status", "source_count", "source_type", "source_code",
    "collection_date", "aggregation_role",
]


def slug(text):
    return re.sub(r"[^a-z0-9]+", "_", str(text).lower()).strip("_")


def write_master(obs, out, report, source_rows):
    """obs: DataFrame with the OBS_COLUMNS. Writes master/ and datasets/."""
    assert obs["observation_id"].is_unique, "duplicate observation_id"
    obs = obs[OBS_COLUMNS].sort_values(
        ["domain", "indicator_id", "category", "year", "period_label"]
    )
    (out / "master").mkdir(parents=True, exist_ok=True)
    obs.to_csv(out / "master" / "observations.csv", index=False, encoding="utf-8-sig")

    for (domain, ind), g in obs.groupby(["domain", "indicator_id"]):
        d = out / "datasets" / domain
        d.mkdir(parents=True, exist_ok=True)
        g.to_csv(d / f"{ind}.csv", index=False, encoding="utf-8-sig")

    rows = []
    for ind, g in obs.groupby("indicator_id"):
        rows.append({
            "indicator_id": ind,
            "indicator_name": source_rows[ind]["title"],
            "domain": g["domain"].iloc[0],
            "expected_unit": g["unit"].iloc[0],
            "observed_units": ",".join(sorted(g["unit"].unique())),
            "year_min": int(g["year"].min()),
            "year_max": int(g["year"].max()),
            "observation_count": len(g),
            "categories": g["category"].nunique(),
            "validation_status": "pending_review",
        })
    pd.DataFrame(rows).sort_values(["domain", "indicator_id"]).to_csv(
        out / "master" / "indicators.csv", index=False, encoding="utf-8-sig")

    srows = []
    for ind, info in source_rows.items():
        n = int((obs["indicator_id"] == ind).sum())
        if n == 0:
            continue
        srows.append({
            "report": report,
            "indicator_id": ind,
            "domain": obs.loc[obs["indicator_id"] == ind, "domain"].iloc[0],
            "source_code": info["code"],
            "title": info["title"],
            "source_type": info["type"],
            "source_url": info["url"],
            "data_points": n,
        })
    pd.DataFrame(srows).sort_values(["domain", "indicator_id"]).to_csv(
        out / "master" / "sources.csv", index=False, encoding="utf-8-sig")
    print(f"  {out.name}: {len(obs)} observations, {obs['indicator_id'].nunique()} indicators")


def base_obs(df, report, source_type, collection_date):
    """Fill the constant columns."""
    df["report"] = report
    df["value_kind"] = "reported"
    df["validation_status"] = "pending_review"
    df["source_count"] = 1
    df["source_type"] = source_type
    df["index_base_year"] = ""
    df["collection_date"] = collection_date
    return df


# --------------------------------------------------------------------------- Ember
EMBER_IND = {
    "Generation (TWh)": ("ember_generation_twh", "electricity", "TWh"),
    "Share of generation (%)": ("ember_share_of_generation_pct", "electricity", "%"),
    "Capacity (GW)": ("ember_capacity_gw", "electricity", "GW"),
    "Emissions (MtCO2e)": ("ember_emissions_mtco2e", "emissions", "MtCO2e"),
    "Share of emissions (%)": ("ember_share_of_emissions_pct", "emissions", "%"),
    "Emissions intensity (gCO2e/kWh)": ("ember_emissions_intensity_gco2_per_kwh", "emissions", "gCO2e/kWh"),
}


def build_ember(root, out):
    src = root / "elec_supply" / "release_generation_yearly_global.csv"
    d = pd.read_csv(src, low_memory=False)
    d = d[d["Area"] == "Tunisia"].copy()
    (out / "raw").mkdir(parents=True, exist_ok=True)
    d.to_csv(out / "raw" / "ember_tunisia_generation_yearly.csv", index=False, encoding="utf-8-sig")

    parts, sources = [], {}
    for col, (ind, domain, unit) in EMBER_IND.items():
        g = d[["Year", "Electricity source", "Is aggregated source", col]].dropna(subset=[col])
        parts.append(pd.DataFrame({
            "indicator_id": ind, "domain": domain, "year": g["Year"].astype(int),
            "period_label": "", "period_type": "year",
            "category": g["Electricity source"], "value": g[col], "unit": unit,
            "aggregation_role": g["Is aggregated source"].astype(str).str.upper().map(
                {"TRUE": "aggregate", "FALSE": "detail"}),
        }))
        sources[ind] = {"code": col, "title": f"Ember - {col}", "type": "file",
                        "url": "https://ember-energy.org/data/"}
    obs = pd.concat(parts, ignore_index=True)
    obs["observation_id"] = ("ember_" + obs["indicator_id"].str.replace("ember_", "", regex=False)
                             + "_" + obs["category"].map(slug) + "_" + obs["year"].astype(str))
    obs = base_obs(obs, "ember_tunisia", "file", "")
    obs["source_code"] = obs["indicator_id"].map(lambda i: sources[i]["code"])
    write_master(obs, out, "ember_tunisia", sources)


# --------------------------------------------------------------------------- OWID
def owid_meta(col):
    """Return (domain, unit) for an OWID column name. 'to_check' = please verify."""
    if col == "population":
        return "demography", "persons"
    if col == "gdp":
        return "economy", "international-$ (OWID gdp)"
    if col == "greenhouse_gas_emissions":
        return "emissions", "MtCO2e"
    if col == "carbon_intensity_elec":
        return "emissions", "gCO2e/kWh"
    if col == "energy_per_gdp":
        return "energy", "kWh per $"
    domain = "electricity" if re.search(r"elec|demand", col) else "energy"
    if col.endswith("_pct") or "_share_" in col or col.endswith("_share"):
        return domain, "%"
    if "per_capita" in col:
        return domain, "kWh/capita"
    if col.endswith("_twh") or re.search(r"electricity|production|consumption|demand|imports", col):
        return domain, "TWh"
    return domain, "to_check"


def build_owid(root, out):
    src = root / "elec_supply" / "owid-energy-data.csv"
    d = pd.read_csv(src, low_memory=False)
    d = d[d["country"] == "Tunisia"].copy()
    (out / "raw").mkdir(parents=True, exist_ok=True)
    d.to_csv(out / "raw" / "owid_tunisia_energy.csv", index=False, encoding="utf-8-sig")

    parts, sources = [], {}
    for col in d.columns:
        if col in ("country", "year", "iso_code"):
            continue
        g = d[["year", col]].dropna(subset=[col])
        if g.empty:
            continue
        domain, unit = owid_meta(col)
        parts.append(pd.DataFrame({
            "indicator_id": "owid_" + col, "domain": domain, "year": g["year"].astype(int),
            "period_label": "", "period_type": "year", "category": col,
            "value": g[col], "unit": unit, "aggregation_role": "",
        }))
        sources["owid_" + col] = {"code": col, "title": f"OWID energy - {col}", "type": "file",
                                  "url": "https://github.com/owid/energy-data"}
    obs = pd.concat(parts, ignore_index=True)
    obs["observation_id"] = obs["indicator_id"] + "_" + obs["year"].astype(str)
    obs = base_obs(obs, "owid_tunisia", "file", "")
    obs["source_code"] = obs["indicator_id"].map(lambda i: sources[i]["code"])
    write_master(obs, out, "owid_tunisia", sources)


# --------------------------------------------------------------------------- Open-Meteo
# Units follow Open-Meteo defaults. Monthly aggregation (sum vs mean) is NOT recorded in the
# file, so every weather row stays "pending_review".
WEATHER_UNITS = {
    "temperature_2m_max": "degC", "temperature_2m_min": "degC", "temperature_2m_mean": "degC",
    "precipitation_sum": "mm", "apparent_temperature_max": "degC",
    "apparent_temperature_mean": "degC", "shortwave_radiation_sum": "MJ/m2",
    "wind_speed_10m_max": "km/h", "wind_gusts_10m_max": "km/h", "precipitation_hours": "hours",
    "et0_fao_evapotranspiration": "mm", "relative_humidity_2m_mean": "%",
    "dew_point_2m_mean": "degC", "cloud_cover_mean": "%", "wet_bulb_temperature_2m_max": "degC",
    "cdd_18": "degC.day", "cdd_24": "degC.day", "hdd_18": "degC.day", "temp_range": "degC",
    "heatwave_days": "days", "temp_anomaly": "degC", "sunshine_hours": "hours",
    "daylight_hours": "hours", "weekend_days": "days", "holiday_days": "days",
    "ramadan_days": "days",
}
CALENDAR = {"weekend_days", "holiday_days", "ramadan_days"}


def build_openmeteo(root, out):
    mdir = root / "openMeteo"
    monthly = pd.read_csv(mdir / "raw" / "weather_tunisia_final_monthly.csv", encoding="utf-8-sig")
    daily = mdir / "raw" / "weather_tunisia_final_daily.csv"
    script = mdir / "download_weather_tunisia_v5.py"

    raw = out / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    monthly.to_csv(raw / "weather_tunisia_final_monthly.csv", index=False, encoding="utf-8-sig")
    gz = raw / "weather_tunisia_final_daily.csv.gz"
    with open(daily, "rb") as fin, gzip.open(gz, "wb", compresslevel=9) as fout:
        shutil.copyfileobj(fin, fout)
    if script.exists():
        shutil.copy(script, raw / script.name)

    parts, sources = [], {}
    for col in monthly.columns:
        if col == "month":
            continue
        unit = WEATHER_UNITS.get(col, "to_check")
        parts.append(pd.DataFrame({
            "indicator_id": col, "domain": "calendar" if col in CALENDAR else "weather",
            "year": monthly["month"].str[:4].astype(int), "period_label": monthly["month"],
            "period_type": "month", "category": "Tunisia (all governorates)",
            "value": monthly[col], "unit": unit, "aggregation_role": "",
        }))
        sources[col] = {"code": col, "title": col.replace("_", " "), "type": "api",
                        "url": "https://open-meteo.com/en/docs/historical-weather-api"}
    obs = pd.concat(parts, ignore_index=True).dropna(subset=["value"])
    obs["observation_id"] = obs["indicator_id"] + "_" + obs["period_label"]
    obs = base_obs(obs, "openmeteo_tunisia", "api", "")
    obs["source_code"] = obs["indicator_id"]
    write_master(obs, out, "openmeteo_tunisia", sources)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--energy-project", required=True, help="path to the energy_project folder")
    ap.add_argument("--output", default="data/dhia", help="output folder (default data/dhia)")
    args = ap.parse_args()
    root, out = Path(args.energy_project), Path(args.output)

    print("Building...")
    build_ember(root, out / "ember")
    build_owid(root, out / "owid")
    build_openmeteo(root, out / "openmeteo")
    print("Done ->", out.resolve())


if __name__ == "__main__":
    main()
