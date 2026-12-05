"""
M1 adapter: reads scripts/modele_M1/master_monthly_tunisia.csv (and
optionally forecast_monthly_tunisia.csv) into the common schema.

Purpose: expose M1's observed/derived demand series without importing any
M1 code. Reads the file as-is via pandas; does not infer schema from the
filename — columns are read and mapped explicitly below, matching what was
verified in docs/existing_data_inventory.md.

Inputs: path to master_monthly_tunisia.csv (and optionally
forecast_monthly_tunisia.csv), both resolved via the caller's config
(input_paths in configs/testing.yaml or configs/development.yaml).
Outputs: CommonDataset with data_type OBSERVED for demand_gwh (flagging
demand_provisional rows via provenance), DERIVED for lag/rolling features
and annual macro variables joined monthly.

Status: IMPLEMENTED (read + map only). Does not implement forecast loading
yet (forecast_monthly_tunisia.csv) — that is a straightforward follow-on,
left out to keep this session's scope to what was actually verified.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from .shared_dataset_loader import CommonDataset, CommonRecord, DataType, LoadStatus

# Columns verified in docs/existing_data_inventory.md. Annual macro variables
# are joined monthly in the source file but are NOT monthly-observed —
# tagged DERIVED per the mixed-frequency design rule.
_DEMAND_COLUMN = "demand_gwh"
_PROVISIONAL_COLUMN = "demand_provisional"
_DERIVED_COLUMNS = [
    "demand_gwh_per_day", "demand_lag1", "demand_lag2", "demand_lag12",
    "demand_roll3", "temp_anomaly", "cdd_18", "cdd_24", "hdd_18",
    "population", "gdp_pc_constant_usd", "industry_share_gdp",
    "population_lag1y", "gdp_pc_constant_usd_lag1y", "industry_share_gdp_lag1y",
]


def load_m1_demand(master_monthly_path: str | Path) -> CommonDataset:
    """Load M1's master monthly table and map it to CommonRecord entries.

    Returns LoadStatus.MISSING if the file does not exist — never raises for
    a missing file, so callers (e.g. the audit CLI) can report it cleanly.
    """
    path = Path(master_monthly_path)
    if not path.exists():
        return CommonDataset.missing(
            path, "M1 master_monthly_tunisia.csv not found at configured path"
        )

    try:
        df = pd.read_csv(path)
    except Exception as exc:  # noqa: BLE001 - we want to report, not crash
        return CommonDataset(
            status=LoadStatus.ERROR,
            records=[],
            source_path=str(path),
            notes=[f"Failed to parse CSV: {exc}"],
        )

    if _DEMAND_COLUMN not in df.columns:
        return CommonDataset(
            status=LoadStatus.ERROR,
            records=[],
            source_path=str(path),
            notes=[
                f"Expected column '{_DEMAND_COLUMN}' not found. Columns "
                f"present: {list(df.columns)}"
            ],
        )

    records: list[CommonRecord] = []
    notes: list[str] = []
    provisional_count = 0

    for _, row in df.iterrows():
        month = str(row.get("month", ""))
        is_provisional = bool(row.get(_PROVISIONAL_COLUMN, False))
        if is_provisional:
            provisional_count += 1

        value = row.get(_DEMAND_COLUMN)
        records.append(
            CommonRecord(
                variable="electricity_demand",
                value=None if pd.isna(value) else float(value),
                unit="GWh",
                timestamp=month,
                frequency="monthly",
                data_type=DataType.OBSERVED,
                source_path=str(path),
                provenance=(
                    "M1 master_monthly_tunisia.csv, column demand_gwh"
                    + (" [PROVISIONAL]" if is_provisional else "")
                ),
            )
        )
        for col in _DERIVED_COLUMNS:
            if col not in df.columns:
                continue
            dval = row.get(col)
            records.append(
                CommonRecord(
                    variable=col,
                    value=None if pd.isna(dval) else float(dval),
                    unit="UNKNOWN",  # units not individually verified per column this session
                    timestamp=month,
                    frequency="monthly" if not col.startswith(("population", "gdp_pc", "industry_share")) else "annual_joined_monthly",
                    data_type=DataType.DERIVED,
                    source_path=str(path),
                    provenance=f"M1 master_monthly_tunisia.csv, column {col}",
                )
            )

    if provisional_count:
        notes.append(
            f"{provisional_count} row(s) flagged demand_provisional=True; "
            f"these are unconfirmed recent months, not final observed values."
        )

    return CommonDataset(
        status=LoadStatus.OK,
        records=records,
        source_path=str(path),
        notes=notes,
    )
