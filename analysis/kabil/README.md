# analysis/kabil - STEG annual-report charts

Cleans `data/kabil/dataset_clean/` and builds 63 charts (PNG + JSON each) plus a gallery to pick from.
No web framework: everything is plain Python (pandas, numpy, matplotlib), so the API can serve the JSON files or import the functions.

## Run (from the repo root)
    pip install -r analysis\requirements.txt
    python -m analysis.kabil.run_all        # clean -> 4 batches -> automatic checks (rebuilds all 63 charts)
    python -m analysis.kabil.select_charts  # 31 ranked picks   -> outputs\kabil\selected\
    python -m analysis.kabil.final_charts   # final 6-chart story -> outputs\kabil\final\
    start analysis\outputs\kabil\gallery.html

In git: the source, `outputs/kabil/selected/`, `outputs/kabil/final/` and `quality_report.md`.
Git-ignored (rebuilt by `run_all`): `outputs/kabil/charts/`, `outputs/kabil/clean/`, `outputs/kabil/gallery.html`.

Single steps: `python -m analysis.kabil.clean`, `...batch1_electricity`, `...batch2_gas`, `...batch3_energy_prices`, `...batch4_infrastructure`, `...check`.

## Outputs (`analysis/outputs/kabil/`)
- `gallery.html` - every PNG with title, type, section, takeaway and id (filter by section)
- `charts/<id>.json`, `charts/<id>.png`, `charts/index.json`
- `quality_report.md` - cleaning steps, overlaps, label collisions, unusable data and why
- `clean/kabil_tidy.csv`, `clean/conflicts.csv`, `clean/series_conflicts.csv`

## Files
- `clean.py` tidy loader + quality report; `series.py` curated series access; `render.py` JSON + PNG + gallery;
  `batchlib.py` helpers; `batch*.py` chart definitions; `check.py` JSON/PNG checks; `run_all.py`.

## JSON schema
Same top-level fields as `analysis/build_charts.py`:
`id, type, section, title, takeaway, x{label,unit,values}, series[{name,unit,group,values}], annotations, source, caveats`.
Types: `line, bar` (existing) + `hbar, stacked_bar, stacked_area, donut, pie, heatmap`.
- `donut`/`pie`: `x.values` = slice labels, `series[0].values` = slice values, extra field `year`.
- `heatmap`: `x` = columns, extra `y{label,values}` = rows, `series[0].values` = matrix (rows x columns), `scale` = `sequential|diverging`.
- `line` may carry `zero: false` (y axis not forced to start at 0).

## Data rules (details in quality_report.md)
- Same series + year in two reports: most recent report kept, conflict logged. Price indices are exempt (each report re-bases to 100): every price chart uses ONE report.
- `2019-2020` columns are year-over-year variation columns (verified) -> year = later year, kind = variation. Variation/percent rows never feed absolute charts.
- Rows with no year are not guessed. Years missing from the reports are not interpolated (lines break).
- Same label in two tables of one report with different values -> flagged `collision`, never merged.
