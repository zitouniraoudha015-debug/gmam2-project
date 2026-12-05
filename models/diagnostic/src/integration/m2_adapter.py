"""
M2 adapter: reads M2's cleaned consumption/production monthly exports into
the common schema. Does not import any M2 code.

Inputs: paths to consommation_monthly_clean.csv and
production_monthly_clean.csv (resolved via config input_paths).
Outputs: CommonDataset per series, data_type OBSERVED, with provenance
carrying the M2 data_flag/provenance_flag columns forward.

Status: IMPLEMENTED for consumption. Production loader is IMPLEMENTED but
marks the result LoadStatus.PARTIAL with an explicit warning, because
docs/existing_data_inventory.md records an unconfirmed quality concern
(null count equal to row count on the value column in one profiling pass)
that was not re-verified non-interactively during this session. Treat
production output from this adapter as provisional until that is resolved.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from .shared_dataset_loader import CommonDataset, CommonRecord, DataType, LoadStatus


def _load_series(path: str | Path, value_column: str, variable_name: str, unit: str) -> CommonDataset:
    path = Path(path)
    if not path.exists():
        return CommonDataset.missing(path, f"M2 file not found: {path.name}")

    try:
        df = pd.read_csv(path)
    except Exception as exc:  # noqa: BLE001
        return CommonDataset(
            status=LoadStatus.ERROR, records=[], source_path=str(path),
            notes=[f"Failed to parse CSV: {exc}"],
        )

    required = {"date", value_column}
    missing_cols = required - set(df.columns)
    if missing_cols:
        return CommonDataset(
            status=LoadStatus.ERROR, records=[], source_path=str(path),
            notes=[f"Missing expected columns {missing_cols}. Present: {list(df.columns)}"],
        )

    notes: list[str] = []
    null_value_count = int(df[value_column].isna().sum())
    total_rows = len(df)
    status = LoadStatus.OK
    if null_value_count == total_rows and total_rows > 0:
        status = LoadStatus.PARTIAL
        notes.append(
            f"ALL {total_rows} rows have a null '{value_column}'. This "
            f"matches an unconfirmed quality concern recorded in "
            f"docs/existing_data_inventory.md. Treat this dataset as "
            f"provisional until re-verified."
        )
    elif null_value_count > 0:
        notes.append(f"{null_value_count}/{total_rows} rows have a null '{value_column}'.")

    records = []
    for _, row in df.iterrows():
        val = row.get(value_column)
        prov_bits = []
        if "data_flag" in df.columns:
            prov_bits.append(f"data_flag={row.get('data_flag')}")
        if "provenance_flag" in df.columns:
            prov_bits.append(f"provenance_flag={row.get('provenance_flag')}")
        if "source" in df.columns:
            prov_bits.append(f"source={row.get('source')}")

        records.append(
            CommonRecord(
                variable=variable_name,
                value=None if pd.isna(val) else float(val),
                unit=unit,
                timestamp=str(row.get("date", "")),
                frequency="monthly",
                data_type=DataType.OBSERVED,
                source_path=str(path),
                provenance="M2 " + path.name + (" | " + "; ".join(prov_bits) if prov_bits else ""),
            )
        )

    return CommonDataset(status=status, records=records, source_path=str(path), notes=notes)


def load_m2_consumption(path: str | Path) -> CommonDataset:
    return _load_series(path, "conso_gwh_clean", "electricity_consumption", "GWh")


def load_m2_production(path: str | Path) -> CommonDataset:
    return _load_series(path, "production_gwh_clean", "electricity_production", "GWh")
