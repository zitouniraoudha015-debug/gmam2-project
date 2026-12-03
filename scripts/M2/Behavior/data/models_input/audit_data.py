print("script started")

import sys
from pathlib import Path

import pandas as pd

DEFAULT = "data/models_input/consommation_monthly_clean.csv"
EXPECTED = ["date", "conso_gwh_clean", "data_flag", "provenance_flag",
            "data_note", "source", "raw_row"]

# Months where the team's revised workbook differs from the older series (GWh)
REFERENCE = {"2016-01": 1218.5, "2016-02": 1185.3, "2016-08": 1359.1,
             "2016-09": 1316.6, "2020-04": 1013.19}


def section(title):
    print("\n" + "=" * 70 + f"\n{title}\n" + "=" * 70)


def main():
    path = Path(sys.argv[1] if len(sys.argv) > 1 else DEFAULT)
    if not path.exists():
        sys.exit(f"File not found: {path.resolve()}")
    df = pd.read_csv(path)
    print(f"File: {path}\nRows: {len(df)}")

    section("1. COLUMNS")
    print("Found:   ", list(df.columns))
    missing = [c for c in EXPECTED if c not in df.columns]
    extra = [c for c in df.columns if c not in EXPECTED]
    print("Missing: ", missing or "none")
    print("Extra:   ", extra or "none")
    if "date" not in df.columns or "conso_gwh_clean" not in df.columns:
        sys.exit("Cannot continue without 'date' and 'conso_gwh_clean'.")

    section("2. DATES")
    dates = pd.to_datetime(df["date"], errors="coerce")
    print("Unparseable dates:", int(dates.isna().sum()))
    months = dates.dt.to_period("M")
    print("First month:", months.min(), "| Last month:", months.max())
    print("Duplicate months:", int(months.duplicated().sum()))
    if months.duplicated().any():
        print(months[months.duplicated(keep=False)].astype(str).tolist())
    full = pd.period_range(months.min(), months.max(), freq="M")
    gaps = [str(m) for m in full.difference(pd.PeriodIndex(months.dropna()))]
    print("Expected months:", len(full), "| Present:", months.nunique())
    print("Missing months:", gaps or "none")
    print("Sorted by date:", bool(dates.is_monotonic_increasing))
    print("Day of month values:", sorted(dates.dt.day.dropna().unique().tolist()))

    section("3. VALUES (conso_gwh_clean)")
    values = pd.to_numeric(df["conso_gwh_clean"], errors="coerce")
    print("Non-numeric or empty:", int(values.isna().sum()))
    print("Zero or negative:", int((values <= 0).sum()))
    print(values.describe().round(2).to_string())
    low, high = values.quantile(0.01), values.quantile(0.99)
    print(f"Months far outside the 1st-99th percentile ({low:.0f} to {high:.0f}):")
    odd = df.assign(month=months.astype(str), value=values)
    odd = odd[(values < low) | (values > high)][["month", "value"]]
    print(odd.to_string(index=False) if len(odd) else "none")

    section("4. FLAGS, SOURCE AND NOTES")
    for col in ("data_flag", "provenance_flag", "source"):
        if col in df.columns:
            print(f"\n{col}:")
            print(df[col].value_counts(dropna=False).to_string())
    if "source" in df.columns:
        changes = df["source"].ne(df["source"].shift()).to_numpy().copy()
        changes[0] = False
        if changes.any():
            print("\nSource changes at months:",
                  months[changes].astype(str).tolist())
    if "data_note" in df.columns:
        notes = df.assign(month=months.astype(str))[df["data_note"].notna()]
        print(f"\nRows with a data_note: {len(notes)}")
        print(notes[["month", "data_note"]].head(40).to_string(index=False))
        if len(notes) > 40:
            print(f"... {len(notes) - 40} more")

    section("5. REFERENCE MONTHS (compare with the team's revised workbook)")
    by_month = pd.Series(values.to_numpy(), index=months.astype(str))
    for m, ref in REFERENCE.items():
        got = by_month.get(m)
        status = "n/a" if got is None or pd.isna(got) else (
            "MATCH" if abs(got - ref) < 1.0 else "DIFFERENT")
        print(f"{m}: file={got}  team={ref}  -> {status}")

    section("6. COMPLETE YEARS")
    per_year = months.dt.year.value_counts().sort_index()
    complete = [int(y) for y, n in per_year.items() if n == 12]
    print("Complete 12-month years:", complete)
    print("Partial years:", {int(y): int(n) for y, n in per_year.items() if n != 12})
    print("\nDone. Copy this output into AUDIT.md and use it to fill config.yaml.")


if __name__ == "__main__":
    main()