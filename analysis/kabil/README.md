# analysis/kabil - STEG annual-report charts

Cleans `data/kabil/dataset_clean/`, builds 63 charts (kept as one self-contained `gallery.html`) and the **final 8-chart story** (`final/`: PNG + JSON for each chart).
No web framework: everything is plain Python (pandas, numpy, matplotlib), so the API can serve the JSON files or import the functions.

## Run (from the repo root)
    pip install -r analysis\requirements.txt
    python -m analysis.kabil.run_all        # clean -> 4 batches -> checks; rebuilds charts/ (63 PNG+JSON), clean/ and gallery.html
    python -m analysis.kabil.final_charts   # final 8 charts, modern style + 2 charts built from the data -> outputs\kabil\final\   (needs charts/, so run run_all first)
    start analysis\outputs\kabil\gallery.html
    start analysis\outputs\kabil\final\final.html

In git: the source, `outputs/kabil/final/` (what the API serves), `outputs/kabil/gallery.html` (all 63 charts, images embedded) and `quality_report.md`.
Git-ignored, rebuilt by `run_all`: `outputs/kabil/charts/` (63 PNG + JSON) and `outputs/kabil/clean/`. Delete them again after rebuilding if you want a lean folder.

Single steps: `python -m analysis.kabil.clean`, `...batch1_electricity`, `...batch2_gas`, `...batch3_energy_prices`, `...batch4_infrastructure`, `...check`.

## Outputs (`analysis/outputs/kabil/`)
- `final/` - the 8 final charts in story order (what the API serves): `png/<id>.png` (2300x1400 px, modern style, in the `png/` subfolder), `json/<id>.json` (in the `json/` subfolder), `index.json` (ranked, with story step, reason and caveats; its `file` field is `json/<id>.json` and its `png` field `png/<id>.png`), `final.html` (images embedded) and **`dashboard.html`**: one offline page with a KPI row and the 8 charts as interactive SVG (hover tooltips, light/dark mode, responsive), computed in the browser from `final/*.json`.
  Story: 1 `sales_total_trend` (how much); 2 `sales_voltage_donut_2025`, 3 `sector_group_donut_2020`, 4 `sector_ranked_bar` (who: voltage, sector groups, sector detail); 5 `sales_growth_by_period` (growth);
  6 `peak_vs_capacity` (supply vs demand), 7 `capacity_by_type_stacked` (capacity mix), 8 `generation_mix_donut_2025` (generation mix). Charts 6 and 7 carry the gross-to-net capacity break (marked).
- `gallery.html` - all 63 charts with title, type, section, takeaway and id (images embedded, filter by section)
- `quality_report.md` - cleaning steps, overlaps, label collisions, unusable data and why
- `charts/` and `clean/` (git-ignored, rebuilt): `charts/<id>.json|png`, `charts/index.json`, `clean/kabil_tidy.csv`, `clean/conflicts.csv`, `clean/series_conflicts.csv`

## Files
- `clean.py` tidy loader + quality report; `series.py` curated series access; `render.py` JSON + PNG + gallery;
  `batchlib.py` helpers; `batch*.py` chart definitions; `check.py` JSON/PNG checks; `run_all.py`;
  `final_charts.py` the final 8-chart story (builds `sales_growth_by_period` and `sector_group_donut_2020` from the data and writes `final/`); `final_style.py` the modern chart style used only by `final/`; `final_dashboard.py` builds `final/dashboard.html` (also run by `final_charts`; it only needs `final/`, so `python -m analysis.kabil.final_dashboard` works without `charts/`).

## Style of the final charts (`final_style.py`)
Bold 32 pt title, grey takeaway as subtitle, small grey note and source, no top/right spines, light horizontal gridlines, thousands separators, legends above the plot, 200 dpi.
Font: Inter / Segoe UI / Helvetica Neue / Arial, whichever is installed first (DejaVu Sans fallback). Colour follows the entity, so a source has the same colour in every chart: voltage BT blue / MT orange / HT green; generation sources combined cycle blue, steam magenta, gas turbines orange, hydro violet, wind green, solar amber.
Palettes were checked with the dataviz palette validator (neighbouring slices/series far apart; solar amber has low contrast on white, so series are always named in a label or list, never by colour alone).
Text is wrapped by measured width; the build fails if any text leaves the canvas or overlaps another text or an axis label.
The 63-chart gallery keeps the compact style of `render.py`.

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
