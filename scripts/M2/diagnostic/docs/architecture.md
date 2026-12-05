# TEI Architecture

Status: design document for a largely unimplemented pipeline. Describes
intended structure, not current behavior beyond `audit`.

## Pipeline stages (see configs/pipeline.yaml)

1. **audit** (IMPLEMENTED) — inventories existing data, validates the source
   registry, attempts to load M1/M2/M3 exports via adapters, writes
   `outputs/source_registry.csv`, `outputs/audit_summary.txt`, and
   `outputs/run_manifest.json`.
2. **acquire-numerical** (NOT IMPLEMENTED) — climate, economic, energy
   market data via `src/acquisition/*` and `src/fetch`.
3. **acquire-news** (NOT IMPLEMENTED) — news/event discovery and collection
   via `src/news_intelligence/discovery` and `collection`.
4. **extract-events** (NOT IMPLEMENTED) — NLP/LLM extraction of structured
   events via `src/news_intelligence/extraction`.
5. **verify-events** (NOT IMPLEMENTED) — cross-source verification via
   `src/news_intelligence/verification`.
6. **integrate** (NOT IMPLEMENTED) — temporal alignment and merge with
   M1/M3 series via `src/temporal_alignment` and `src/integration`.
7. **analyze** (NOT IMPLEMENTED) — statistics/econometrics via
   `src/statistical_analysis`, `src/econometrics`, `src/event_analysis`.
8. **report** (NOT IMPLEMENTED) — final reports via `src/reporting`.

## Data flow (intended)

```
External sources ──> src/fetch ──> data/raw/ ──> src/ingestion ──>
data/interim/ ──> src/preprocessing + src/validation ──> data/processed/
                                                              │
M1/M2/M3 exports ──> src/integration adapters ───────────────┤
                                                              ▼
                               src/temporal_alignment ──> integrated datasets
                                                              │
                                                              ▼
                        src/feature_engineering, src/event_analysis,
                        src/statistical_analysis, src/econometrics
                                                              │
                                                              ▼
                                  src/visualization, src/reporting
```

## Why adapters, not direct reads, for M1/M2/M3

- Enforces the "read-only, no code import" constraint structurally.
- Lets TEI report `MISSING`/`PARTIAL`/`ERROR` per dataset without crashing
  the whole pipeline (see `src/integration/shared_dataset_loader.py`).
- Centralizes the OBSERVED/PREDICTED/DERIVED/OPTIMIZED/SIMULATED tagging
  decision in one place per component, instead of scattering assumptions
  throughout analysis code.

## Why a shared fetch layer, not per-source HTTP calls

- Centralizes robots.txt compliance, rate limiting, retry/backoff, caching
  and snapshotting so every acquisition module gets these for free and
  consistently (see `src/fetch/`).
- Makes "one source fails, pipeline continues" an architectural property
  (per-source status: OK/UNAVAILABLE/BLOCKED/FAILED) rather than something
  each scraper has to reimplement.

## Language handling

Original article text (en/fr/ar) is always preserved as collected.
Extracted structured fields (event category, entities, dates) are
normalized to English for consistent downstream classification/analysis,
per `configs/taxonomy.yaml languages_supported`. Normalization is NOT
IMPLEMENTED.

## Run modes

See `README.md` "Run modes" section and `configs/testing.yaml` /
`configs/development.yaml` for the concrete config shape.
