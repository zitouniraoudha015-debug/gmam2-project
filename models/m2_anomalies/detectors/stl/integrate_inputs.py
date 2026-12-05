#!/usr/bin/env python3
"""Join cleaned electricity series and M1 data without conflating measures."""
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
DEFAULT_PATHS = {
    "consumption": BASE / "cleaned/consumption_monthly_cleaned.csv",
    "production": BASE / "cleaned/production_monthly_cleaned.csv",
    "master": ROOT / "scripts/modele_M1/master_monthly_tunisia.csv",
    "oos": ROOT / "scripts/modele_M1/oos_residuals_tunisia.csv",
}
OUTPUT = BASE / "cleaned/integrated_monthly_tunisia.csv"


def load_monthly(path, required, prefix):
    frame = pd.read_csv(path)
    missing = (set(required) | {"month"}) - set(frame.columns)
    if missing:
        raise ValueError(f"{path}: missing columns {sorted(missing)}")
    dates = pd.to_datetime(frame["month"], format="mixed", errors="coerce")
    if dates.isna().any():
        raise ValueError(f"{path}: invalid month")
    frame["month"] = dates.dt.to_period("M").dt.to_timestamp()
    if frame["month"].duplicated().any():
        raise ValueError(f"{path}: duplicate months")
    return frame.set_index("month").add_prefix(prefix).sort_index()


def build_panel(paths=DEFAULT_PATHS):
    consumption = load_monthly(paths["consumption"], ["consumption_gwh"], "consumption_")
    production = load_monthly(paths["production"], ["production_gwh"], "production_")
    master = load_monthly(paths["master"], ["demand_gwh", "ctx_generation_gwh"], "m1_master_")
    oos = load_monthly(paths["oos"], ["actual_gwh", "run_id"], "m1_oos_")
    panel = consumption.join([production, master, oos], how="outer").sort_index()
    panel = panel.reindex(pd.date_range(panel.index.min(), panel.index.max(), freq="MS", name="month"))
    master_actual = pd.to_numeric(panel["m1_master_demand_gwh"], errors="raise")
    oos_actual = pd.to_numeric(panel["m1_oos_actual_gwh"], errors="raise")
    panel["m1_actual_gwh"] = master_actual.combine_first(oos_actual)
    panel["m1_actual_source"] = pd.Series(pd.NA, index=panel.index, dtype="string")
    panel.loc[master_actual.notna(), "m1_actual_source"] = "master_demand_gwh"
    panel.loc[master_actual.isna() & oos_actual.notna(), "m1_actual_source"] = "oos_actual_gwh"
    panel["m1_oos_minus_master_gwh"] = oos_actual - master_actual
    panel["m1_oos_master_conflict"] = pd.Series(pd.NA, index=panel.index, dtype="boolean")
    overlap = oos_actual.notna() & master_actual.notna()
    panel.loc[overlap, "m1_oos_master_conflict"] = (oos_actual[overlap] - master_actual[overlap]).abs() > 0.000001
    panel["production_minus_m1_generation_gwh"] = (
        pd.to_numeric(panel["production_production_gwh"], errors="raise")
        - pd.to_numeric(panel["m1_master_ctx_generation_gwh"], errors="raise")
    )
    panel.index = panel.index.strftime("%Y-%m")
    return panel.reset_index()


def write_panel(paths=DEFAULT_PATHS, output=OUTPUT):
    panel = build_panel(paths)
    output.parent.mkdir(parents=True, exist_ok=True)
    panel.to_csv(output, index=False)
    return panel


def build_combined(panel, kind):
    """Build a target series with explicit priority and measurement provenance."""
    if kind not in ("consumption", "production"):
        raise ValueError(f"Unknown series: {kind}")
    prefix = kind + "_"
    value_column = prefix + kind + "_gwh"
    primary = pd.to_numeric(panel[value_column], errors="raise")
    result = pd.DataFrame({"month": panel["month"], kind + "_gwh": primary})
    result["value_status"] = panel.get(prefix + "value_status", pd.Series("observed", index=panel.index)).fillna("observed")
    result["quality_flag"] = panel.get(prefix + "quality_flag", pd.Series("", index=panel.index)).fillna("")
    result["source"] = panel.get(prefix + "source", pd.Series("", index=panel.index)).fillna("")
    result["selected_source"] = "cleaned_" + kind
    result["measurement_basis"] = kind + "_reported"
    result["run_id"] = ""
    result["demand_provisional"] = pd.NA
    missing = primary.isna()
    if kind == "consumption":
        oos = pd.to_numeric(panel["m1_oos_actual_gwh"], errors="raise")
        master = pd.to_numeric(panel["m1_master_demand_gwh"], errors="raise")
        use_oos = missing & oos.notna()
        use_master = missing & ~use_oos & master.notna()
        result.loc[use_oos, kind + "_gwh"] = oos[use_oos]
        result.loc[use_master, kind + "_gwh"] = master[use_master]
        result.loc[use_oos, "selected_source"] = "m1_oos_actual_gwh"
        result.loc[use_master, "selected_source"] = "m1_master_demand_gwh"
        proxy = use_oos | use_master
        result.loc[proxy, "value_status"] = "proxy_generation_equivalent"
        result.loc[proxy, "measurement_basis"] = "m1_demand_generation_equivalent_proxy"
        result.loc[proxy, "source"] = "M1 demand/Ember; generation-equivalent, not verified end-use consumption"
        result.loc[use_oos, "run_id"] = panel.loc[use_oos, "m1_oos_run_id"].fillna("")
        if "m1_master_demand_provisional" in panel:
            result.loc[proxy, "demand_provisional"] = panel.loc[proxy, "m1_master_demand_provisional"]
    else:
        generation = pd.to_numeric(panel["m1_master_ctx_generation_gwh"], errors="raise")
        use_master = missing & generation.notna()
        result.loc[use_master, kind + "_gwh"] = generation[use_master]
        result.loc[use_master, "selected_source"] = "m1_master_ctx_generation_gwh"
        result.loc[use_master, "measurement_basis"] = "m1_generation"
        result.loc[use_master, "value_status"] = "observed"
        result.loc[use_master, "source"] = "M1 master Ember monthly generation"
        if "m1_master_demand_provisional" in panel:
            result.loc[use_master, "demand_provisional"] = panel.loc[use_master, "m1_master_demand_provisional"]
    still_missing = result[kind + "_gwh"].isna()
    result.loc[still_missing, ["selected_source", "measurement_basis", "value_status"]] = pd.NA
    result["measurement_break"] = result["measurement_basis"].notna() & result["measurement_basis"].ne(result["measurement_basis"].shift())
    if len(result):
        result.loc[result.index[0], "measurement_break"] = False
    return result


def write_combined(panel, output_dir=BASE / "cleaned"):
    for kind in ("consumption", "production"):
        build_combined(panel, kind).to_csv(output_dir / (kind + "_combined.csv"), index=False)


if __name__ == "__main__":
    result = write_panel()
    write_combined(result)
    print(f"Integrated {len(result)} months into {OUTPUT}")