#!/usr/bin/env python3
"""Clean the monthly consumption and production inputs without changing the raw files."""

import json
from pathlib import Path

import pandas as pd


BASE = Path(__file__).resolve().parent
RAW = BASE / "input" / "raw"
OUTPUT = BASE / "cleaned"

# These workbook values differ from the previously supplied consumption series.
# The replacement workbook does not explain whether they are measured or modeled.
KNOWN_REVISIONS = {
    "2016-01": 1218.5, "2016-02": 1185.3, "2016-08": 1359.1,
    "2016-09": 1316.6, "2020-04": 1013.19348,
}


def read_production(path):
    """Accept both the original comma-separated and revised semicolon CSV."""
    with path.open(encoding="utf-8-sig", newline="") as handle:
        header = handle.readline().strip()
    expected = ["month", "production_gwh", "source_bulletin"]
    separators = [sep for sep in (",", ";") if [part.strip() for part in header.split(sep)] == expected]
    if len(separators) != 1:
        raise ValueError(f"Unrecognized production CSV header: {header!r}")
    return pd.read_csv(path, sep=separators[0], encoding="utf-8-sig")


def clean_series(frame, date_col, value_col, source_col, output_value_col):
    """Normalize a monthly series and estimate missing values from adjacent years."""
    df = frame[[date_col, value_col, source_col]].copy()
    df.columns = ["month", output_value_col, "source"]
    dates = pd.to_datetime(df["month"], errors="coerce")
    if dates.isna().any():
        raise ValueError("Invalid or missing month in input")
    df["month"] = dates.dt.to_period("M").dt.to_timestamp()
    if df["month"].duplicated().any():
        raise ValueError("Duplicate months require manual review")
    original_rows = len(df)
    df[output_value_col] = pd.to_numeric(df[output_value_col], errors="raise")
    df["source"] = df["source"].astype("string").str.strip().replace({"": pd.NA, "—": pd.NA, "-": pd.NA})
    df = df.set_index("month").sort_index()
    df = df.reindex(pd.date_range(df.index.min(), df.index.max(), freq="MS", name="month"))
    df["original_value_gwh"] = df[output_value_col]
    invalid = df[output_value_col].isna() | (df[output_value_col] <= 0)
    df.loc[invalid, output_value_col] = float("nan")
    observed = df[output_value_col].copy()
    df["value_status"] = "observed"
    df.loc[invalid, "value_status"] = "missing"

    # Only use actual observations; never use one estimate to create another.
    for month in df.index[invalid]:
        previous = month - pd.DateOffset(years=1)
        following = month + pd.DateOffset(years=1)
        if previous in observed.index and following in observed.index:
            a, b = observed.loc[previous], observed.loc[following]
            if pd.notna(a) and pd.notna(b):
                df.loc[month, output_value_col] = (a + b) / 2
                df.loc[month, "value_status"] = "estimated_seasonal_average"

    # Flag extreme observations for manual review, rather than erase possible anomalies.
    df["quality_flag"] = ""
    for month in df.index[~invalid]:
        neighbors = [month + pd.DateOffset(years=offset) for offset in (-2, -1, 1, 2)]
        comparison = observed.reindex(neighbors).dropna()
        if len(comparison) >= 3:
            ratio = observed.loc[month] / comparison.median()
            if ratio < 0.5 or ratio > 1.8:
                df.loc[month, "quality_flag"] = "extreme_vs_same_month_review"

    summary = {
        "input_rows": original_rows,
        "output_rows": len(df),
        "first_month": df.index.min().strftime("%Y-%m"),
        "last_month": df.index.max().strftime("%Y-%m"),
        "inserted_months": len(df) - original_rows,
        "invalid_or_missing_input_values": int(invalid.sum()),
        "estimated_values": int((df["value_status"] == "estimated_seasonal_average").sum()),
        "unfilled_values": int(df[output_value_col].isna().sum()),
        "missing_source_references": int(df["source"].isna().sum()),
        "extreme_values_for_review": int((df["quality_flag"] != "").sum()),
    }
    df.index = df.index.strftime("%Y-%m")
    return df.reset_index(), summary


def main():
    workbook = RAW / "Ecart_conso_prod.xlsx"
    consumption = pd.read_excel(workbook, sheet_name="Dataset")
    consumption["Source"] = "Ecart_conso_prod.xlsx, Dataset sheet; original source not specified"
    production = read_production(RAW / "production_final_INS.csv")
    cleaned_consumption, consumption_summary = clean_series(
        consumption, "Date", "Consommation", "Source", "consumption_gwh"
    )
    # Do not present undocumented corrections as verified measurements or score them.
    revisions = cleaned_consumption["month"].map(KNOWN_REVISIONS)
    revision_mask = revisions.notna() & (cleaned_consumption["consumption_gwh"] - revisions).abs().lt(1e-6)
    cleaned_consumption.loc[revision_mask, "value_status"] = "corrected_unverified"
    consumption_summary["corrected_unverified_values"] = int(revision_mask.sum())
    cleaned_production, production_summary = clean_series(
        production, "month", "production_gwh", "source_bulletin", "production_gwh"
    )
    OUTPUT.mkdir(parents=True, exist_ok=True)
    cleaned_consumption.to_csv(OUTPUT / "consumption_monthly_cleaned.csv", index=False)
    cleaned_production.to_csv(OUTPUT / "production_monthly_cleaned.csv", index=False)
    (OUTPUT / "consumption_sources.txt").write_text(
        "Input: Ecart_conso_prod.xlsx, Dataset sheet, Consommation column.\n"
        "The workbook has no source sheet and does not document the provenance or correction method of its values.\n"
        "Five values differ from the previously supplied consumption workbook and are marked corrected_unverified.\n",
        encoding="utf-8",
    )
    summaries = {"consumption": consumption_summary, "production": production_summary}
    (OUTPUT / "cleaning_summary.json").write_text(json.dumps(summaries, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summaries, indent=2))


if __name__ == "__main__":
    main()