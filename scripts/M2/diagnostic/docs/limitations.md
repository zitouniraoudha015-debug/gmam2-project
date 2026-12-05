# TEI Limitations

This document is honest about what TEI can and cannot claim, both now and
once fully implemented. Read this before trusting any TEI output.

## Current session limitations (as of this scaffold)

- **No real data acquisition has occurred.** All `src/acquisition/*` and
  `src/news_intelligence/*` modules raise `NotImplementedError`. Nothing in
  `configs/sources.yaml` has actually been fetched.
- **No events have been extracted, classified, or verified.** Any future
  "historical_events.csv" is aspirational until these modules are built.
- **No statistical or causal analysis has been performed.** All outputs
  claiming a relationship between external factors and Tunisia electricity
  series are NOT IMPLEMENTED.
- **The existing-data inventory is partial, not exhaustive.** See
  `docs/existing_data_inventory.md` section 6 for an explicit list of what
  was NOT confirmed (duplicate file hashes, M2 production data quality,
  STL_decomposition cleaned-file reconciliation, full column dictionaries
  for `data/dhia/*` sources).
- **The `audit` command's quality checks are shallow.** It reports
  load status (OK/MISSING/PARTIAL/ERROR) and row counts per adapter; it does
  not yet compute a full `data_quality_report.json` (see
  `src/reporting/data_quality_report.py`).

## Structural limitations by design

- **An M2 anomaly never proves an external event occurred, and an
  identified external event never proves it caused a given anomaly or
  change in consumption/production.** Any output that links the two must
  carry an explicit `relationship_interpretation_status` (see
  `configs/taxonomy.yaml`) and the weakest honest status should be preferred
  when in doubt.
- **`CAUSAL_EVIDENCE` is reserved for analyses with a defensible causal
  identification strategy** (e.g., a clean, exogenous event timing with a
  pre-registered event-study design, or a difference-in-differences setup
  with a credible parallel-trends check). Mere correlation, even if
  statistically significant, is at most `ROBUST_ASSOCIATION`.
- **LLM output is never verification.** An LLM extracting "this article
  describes event X" is an `UNVERIFIED` candidate at best. Verification
  requires independent corroboration (see
  `src/news_intelligence/verification/`).
- **Annual data is never silently upsampled to monthly.** Any analysis that
  mixes annual (e.g. GDP) and monthly (e.g. demand) series must document and
  justify the specific alignment choice (see `configs/analysis.yaml
  mixed_frequency_policy`).
- **No silent imputation or outlier deletion.** Any imputed value is
  computed by a configurable, documented method and stored separately from
  the original observation (see `configs/analysis.yaml imputation`).
- **Weather is not assumed uniform across Tunisia.** Station/grid-point
  coverage is preserved and documented; a single location's weather is never
  presented as representative of the whole country without saying so.

## Data provenance limitations

- TEI does not own and cannot assert the license of any dataset it reads
  from M1/M2/M3 exports or from `data/<contributor>/` folders. Where a
  license is unknown, it is marked `UNKNOWN`, never assumed permissive.
- Duplicate-file detection in this session was attempted but not
  conclusively confirmed for at least two file pairs (see
  `docs/existing_data_inventory.md` sections 2 and 4). Treat "PROBABLE
  DUPLICATE" as exactly that — probable, not confirmed.

## Network / fetch limitations

- The shared fetch layer (`src/fetch/`) is an interface only. No request has
  ever been made through it. robots.txt compliance, rate limiting, and
  snapshotting are documented requirements, not yet enforced behavior.
- Playwright-based scraping is explicitly discouraged and gated behind a
  `NotImplementedError` with a policy message — it must never become a
  default path for sources that simple HTTP fetch can handle.

## What would make this document shorter

Implementing and testing each module listed above, then moving its
"NOT IMPLEMENTED" caveat here into a dated changelog of what became
implemented and when, with the actual verification evidence (test results,
real fetch logs, confirmed hashes) attached.
