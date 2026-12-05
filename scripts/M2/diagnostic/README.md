# TEI — Tunisia Energy Intelligence

Status: **scaffold only**. Most functionality in this module is
**NOT IMPLEMENTED**. Only `audit`-related data loading and basic CLI
plumbing are functional. Do not treat any numeric output from this module as
a finished analysis.

## What TEI is

TEI is an independent, parallel component to M1 (demand forecasting), M2
(anomaly detection) and M3 (international benchmark). TEI studies **external
factors** — climate, economic indicators, energy markets, and
political/regulatory/news-derived events — and their relationship with
Tunisian electricity consumption and production, from 2011-01-01 to the
latest available data. It is a historical reconstruction effort, not a
live-monitoring system.

TEI does **not** re-acquire or duplicate electricity consumption/production
data. It reuses existing exports from M1/M2/M3 through read-only adapters
(`src/integration/`).

## Hard rules (do not violate)

- TEI code, configs, data and outputs stay inside `TEI/`. Nothing outside
  this folder is ever modified, moved or deleted by TEI.
- All data outside `TEI/` (including M1/M2/M3 exports) is read-only input.
- TEI never imports M1/M2/M3 implementation code — only reads their output
  files via adapters.
- No hard-coded machine-specific paths. All paths are relative to `TEI/` or
  configurable via YAML/env vars.
- No API keys in source code. Use environment variables, documented in
  `.env.example` (placeholders only — never real keys).
- Nothing is fabricated. Unknown values are marked `UNKNOWN` or `TO_VERIFY`,
  never guessed.
- Large raw files never go into Git. See `.gitignore` in this folder.
- A failed step is reported as failed — it is never silently treated as
  success.

## Directory layout

```
TEI/
  src/                     Python source (see module docstrings for status)
  configs/                 YAML configuration files (development/testing/sources/...)
  data/
    raw/                   Raw downloaded/scraped snapshots (gitignored, immutable once written)
    interim/               Intermediate cleaning outputs
    processed/             Final analysis-ready datasets
    test/                  Fixtures and outputs for offline/integration tests only
  tests/                   unit / integration / data_validation / fixtures
  notebooks/               Exploratory notebooks (not part of the pipeline)
  outputs/                 Run artifacts: source_registry.csv, data_quality_report.json,
                            run_manifest.json; outputs/test/ for test runs only
  docs/                    architecture.md, source_catalog.md, limitations.md,
                            data_dictionary.md, existing_data_inventory.md
  requirements.txt
  .env.example
  .gitignore
```

## Setup

1. Create a dedicated virtual environment **inside or alongside `TEI/`**
   (kept separate from the root project `.venv`):
   ```powershell
   cd TEI
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and fill in only the keys you actually have.
   TEI runs with reduced functionality (no LLM features, no keyed APIs) when
   variables are absent — it must not crash.

## Environment variables

See `.env.example` for the full, documented list. Categories:
- Per-source API keys (NASA POWER needs none; ERA5/CDS, EIA, FRED do).
- `TEI_USER_AGENT` — required for any HTTP fetch (identifies the client to
  remote servers, used for robots.txt-compliant scraping).
- `TEI_LLM_PROVIDER` / `TEI_LLM_MODEL` / provider API key — optional; when
  unset, all non-LLM functionality must still run.

## Run modes

Configured via `--config` on every CLI command:

- **Offline (`configs/testing.yaml`, network disabled):** no network calls,
  local fixtures only, mocked APIs/LLM. Safe to run anywhere, anytime.
- **Integration (`configs/testing.yaml`, network enabled selectively):**
  reads real M1/M3 exports, takes small external samples.
- **Historical research (`configs/development.yaml`):** full 2011→present
  range, all enabled sources, no mocking.

Testing configurations must only ever write to `TEI/data/test/` and
`TEI/outputs/test/`. They must never write into `M1/`, `M2/`, `M3/` or any
path outside `TEI/`.

## Running the CLI

From inside `TEI/`:

```powershell
python src/cli.py audit --config configs/testing.yaml
```

Only `audit` is implemented in this session. All other commands
(`acquire-numerical`, `acquire-news`, `extract-events`, `verify-events`,
`integrate`, `analyze`, `report`, `run-all`) print `NOT IMPLEMENTED`, log a
clear message, and exit with a non-zero status code.

## Running tests

```powershell
cd TEI
pytest tests/ -v
```

Tests cover: config loading, source registry schema validation, path-safety
(TEI never writes outside `TEI/`), adapter behavior when a dataset is
missing, run-manifest creation, and the `audit` CLI command. They do not
cover acquisition, NLP or statistical logic, because that logic does not
exist yet.

## Data layers

- **raw/** — exact snapshots as retrieved (HTML, JSON, CSV), with retrieval
  timestamp and content hash recorded in metadata. Immutable once written.
  Gitignored (also covered by the repository root `.gitignore` pattern
  `raw/`).
- **interim/** — intermediate, partially cleaned data. Not analysis-ready.
- **processed/** — final, documented, analysis-ready datasets described in
  `docs/data_dictionary.md`.

## Status of this module

See the end-of-session report delivered in chat for a full breakdown of what
works, what doesn't, and recommended next steps. In short: scaffolding,
schema, registry, and the `audit` path are functional; acquisition, NLP,
event extraction, verification, statistical analysis and reporting are
explicitly **NOT IMPLEMENTED**.
