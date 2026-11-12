# Raw data

Files here are inputs and are never edited by the pipeline.

| File | Content | Provider |
|---|---|---|
| `electricity_mix.csv` | Annual and monthly generation and installed capacity by technology | Ember |
| `energy_tunisia.csv` | Annual demand, generation, CO2 intensity and other national series | Ember, World Bank, Our World in Data |
| `macro_tunisia.csv` | Population and GDP (constant 2015 US$) | World Bank |
| `countries_energy.csv`, `countries_reference.csv` | Energy indicators for Tunisia and 12 comparator countries, and their names | Ember |
| `metadata/` | Source catalogue and snapshot manifest that came with the files | |

`data/external/steg_peak_demand.csv` holds the annual peak demand (MW) from STEG annual reports.

These are cleaned extracts, not the providers' original downloads. To refresh them, replace the
files with newer extracts that keep the same columns, then run `make all`.
