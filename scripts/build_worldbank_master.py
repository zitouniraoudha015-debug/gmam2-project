"""
Convert the World Bank download (wb_tunisia_long.csv) into the same layout
used by data/rapport_2015 and data/rapport_2025.

Usage (from the repo root, D:\\gmam2-project):
    python scripts/build_worldbank_master.py --input D:\\energy_project\\worldbank\\wb_tunisia_long.csv

Output (default data/worldbank/):
    datasets/<domain>/<indicator_id>.csv   one file per indicator
    master/indicators.csv                  one row per indicator
    master/observations.csv                all values, same columns as the rapport_* files
    master/sources.csv                     World Bank code + API URL for each indicator
    raw/wb_tunisia_long.csv                untouched copy of the downloaded file
"""
import argparse
import shutil
from pathlib import Path

import pandas as pd

REPORT = "worldbank_tunisia"

# indicator_id (the "column" name in the download) -> (domain, unit)
META = {
    # electricity
    "electricity_access_pct": ("electricity", "%"),
    "electric_consumption_kwh_per_capita": ("electricity", "kWh/capita"),
    "grid_losses_pct_of_output": ("electricity", "%"),
    "electricity_from_fossil_pct": ("electricity", "%"),
    "electricity_from_gas_pct": ("electricity", "%"),
    "electricity_from_renewables_pct": ("electricity", "%"),
    # energy
    "renewable_share_final_energy_pct": ("energy", "%"),
    "energy_use_kg_oil_eq_per_capita": ("energy", "kg oil eq/capita"),
    "energy_imports_net_pct_of_use": ("energy", "%"),
    "gdp_per_unit_energy_use": ("energy", "PPP$ per kg oil eq"),
    # economy
    "gdp_current_usd": ("economy", "USD"),
    "gdp_constant_2015_usd": ("economy", "USD (2015)"),
    "gdp_per_capita_constant_usd": ("economy", "USD (2015)"),
    "gdp_growth_pct": ("economy", "%"),
    "inflation_pct": ("economy", "%"),
    "industry_value_added_pct_gdp": ("economy", "% of GDP"),
    "manufacturing_pct_gdp": ("economy", "% of GDP"),
    "services_pct_gdp": ("economy", "% of GDP"),
    "unemployment_pct": ("economy", "%"),
    # demography
    "population": ("demography", "persons"),
    "population_growth_pct": ("demography", "%"),
    "urban_population_pct": ("demography", "%"),
    "pop_15_64_pct": ("demography", "%"),
    "pop_65_plus_pct": ("demography", "%"),
    # tourism
    "tourist_arrivals": ("tourism", "arrivals"),
    "tourism_receipts_usd": ("tourism", "USD"),
}

OBS_COLUMNS = [
    "observation_id", "report", "indicator_id", "domain", "year", "period_label",
    "period_type", "category", "value", "unit", "index_base_year", "value_kind",
    "validation_status", "source_count", "source_type", "source_code",
    "collection_date",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, help="path to wb_tunisia_long.csv")
    ap.add_argument("--output", default="data/worldbank", help="output folder")
    args = ap.parse_args()

    src = Path(args.input)
    out = Path(args.output)
    df = pd.read_csv(src, encoding="utf-8-sig")
    df = df.dropna(subset=["value"]).copy()

    unknown = sorted(set(df["column"]) - set(META))
    if unknown:
        print("WARNING: no domain/unit defined for:", unknown, "-> using 'unmapped'")

    df["indicator_id"] = df["column"]
    df["domain"] = df["indicator_id"].map(lambda c: META.get(c, ("unmapped", ""))[0])
    df["unit"] = df["indicator_id"].map(lambda c: META.get(c, ("unmapped", ""))[1])
    df = df.sort_values(["domain", "indicator_id", "year"]).reset_index(drop=True)

    obs = pd.DataFrame({
        "observation_id": df["code"] + "_" + df["country"] + "_" + df["year"].astype(str),
        "report": REPORT,
        "indicator_id": df["indicator_id"],
        "domain": df["domain"],
        "year": df["year"].astype(int),
        "period_label": "",
        "period_type": "year",
        "category": df["indicator_name"],
        "value": df["value"],
        "unit": df["unit"],
        "index_base_year": "",
        "value_kind": "reported",
        "validation_status": "pending_review",
        "source_count": 1,
        "source_type": "api",
        "source_code": df["code"],
        "collection_date": df["collection_date"],
    })[OBS_COLUMNS]

    # master/observations.csv
    (out / "master").mkdir(parents=True, exist_ok=True)
    obs.to_csv(out / "master" / "observations.csv", index=False, encoding="utf-8-sig")

    # datasets/<domain>/<indicator_id>.csv
    for (domain, ind), g in obs.groupby(["domain", "indicator_id"]):
        d = out / "datasets" / domain
        d.mkdir(parents=True, exist_ok=True)
        g.to_csv(d / f"{ind}.csv", index=False, encoding="utf-8-sig")

    # master/indicators.csv
    ind_rows = []
    for ind, g in obs.groupby("indicator_id"):
        ind_rows.append({
            "indicator_id": ind,
            "indicator_name": g["category"].iloc[0],
            "domain": g["domain"].iloc[0],
            "expected_unit": g["unit"].iloc[0],
            "observed_units": g["unit"].iloc[0],
            "year_min": int(g["year"].min()),
            "year_max": int(g["year"].max()),
            "observation_count": len(g),
            "categories": g["category"].nunique(),
            "validation_status": "pending_review",
        })
    pd.DataFrame(ind_rows).sort_values(["domain", "indicator_id"]).to_csv(
        out / "master" / "indicators.csv", index=False, encoding="utf-8-sig")

    # master/sources.csv
    src_rows = []
    for ind, g in df.groupby("indicator_id"):
        code = g["code"].iloc[0]
        src_rows.append({
            "report": REPORT,
            "indicator_id": ind,
            "domain": g["domain"].iloc[0],
            "source_code": code,
            "title": g["indicator_name"].iloc[0],
            "source_type": "api",
            "source_url": f"https://api.worldbank.org/v2/country/TUN/indicator/{code}?format=json",
            "collection_date": g["collection_date"].iloc[0],
            "data_points": len(g),
        })
    pd.DataFrame(src_rows).sort_values(["domain", "indicator_id"]).to_csv(
        out / "master" / "sources.csv", index=False, encoding="utf-8-sig")

    # keep the untouched download for traceability
    (out / "raw").mkdir(exist_ok=True)
    shutil.copy(src, out / "raw" / src.name)

    print(f"{len(obs)} observations, {obs['indicator_id'].nunique()} indicators "
          f"-> {out.resolve()}")


if __name__ == "__main__":
    main()
