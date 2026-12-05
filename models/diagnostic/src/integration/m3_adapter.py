"""
M3 adapter: reads M3's international benchmark export into the common
schema. Does not import any M3 code.

IMPORTANT (confirmed decision, see chat history): M3 is an international
country benchmark (14 countries, 2010-2024), NOT a Tunisia
production-optimization model. `load_m3_production()` therefore always
returns LoadStatus.MISSING — there is no Tunisia production/optimization
series in M3 to load, and this adapter must not fabricate one by mapping
benchmark indicators onto production.

Inputs: path to country_benchmark.csv (resolved via config input_paths).
Outputs:
  - load_m3_benchmark(): CommonDataset of benchmark records, data_type
    DERIVED, restricted to country == "TUN" rows if present, else all rows
    with a note that no Tunisia-specific filter could be applied.
  - load_m3_production(): always CommonDataset.missing(...) with an
    explanatory note (see docstring above).

Status: IMPLEMENTED.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from .shared_dataset_loader import CommonDataset, CommonRecord, DataType, LoadStatus


def load_m3_production(country_benchmark_path: str | Path) -> CommonDataset:
    return CommonDataset.missing(
        country_benchmark_path,
        "M3 does not produce a Tunisia production/optimization series. "
        "M3 is an international country benchmark (see "
        "docs/existing_data_inventory.md section 4). This is a confirmed "
        "design decision, not a bug - do not map benchmark indicators onto "
        "production.",
    )


def load_m3_benchmark(country_benchmark_path: str | Path) -> CommonDataset:
    path = Path(country_benchmark_path)
    if not path.exists():
        return CommonDataset.missing(path, "M3 country_benchmark.csv not found at configured path")

    try:
        df = pd.read_csv(path)
    except Exception as exc:  # noqa: BLE001
        return CommonDataset(
            status=LoadStatus.ERROR, records=[], source_path=str(path),
            notes=[f"Failed to parse CSV: {exc}"],
        )

    required = {"country", "indicator", "unit", "mean_window"}
    missing_cols = required - set(df.columns)
    if missing_cols:
        return CommonDataset(
            status=LoadStatus.ERROR, records=[], source_path=str(path),
            notes=[f"Missing expected columns {missing_cols}. Present: {list(df.columns)}"],
        )

    notes: list[str] = []
    subset = df
    if "country" in df.columns:
        tun_mask = df["country"].astype(str).str.upper().isin(["TUN", "TUNISIA"])
        if tun_mask.any():
            subset = df[tun_mask]
        else:
            notes.append(
                "No row matched country in {'TUN','TUNISIA'}; returning all "
                "countries unfiltered. Verify the country code convention "
                "used in this file before relying on Tunisia-only subsets."
            )

    records = []
    for _, row in subset.iterrows():
        val = row.get("mean_window")
        records.append(
            CommonRecord(
                variable=f"benchmark_{row.get('indicator', 'unknown')}",
                value=None if pd.isna(val) else float(val),
                unit=str(row.get("unit", "UNKNOWN")),
                timestamp=str(row.get("window_end", row.get("window_start", ""))),
                frequency="annual",
                data_type=DataType.DERIVED,
                source_path=str(path),
                provenance=f"M3 country_benchmark.csv, country={row.get('country')}",
            )
        )

    return CommonDataset(status=LoadStatus.OK, records=records, source_path=str(path), notes=notes)
