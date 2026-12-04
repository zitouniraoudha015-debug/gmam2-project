# M3 country references

Files: `country_references.csv` (14 rows, one per country/lever reference) and `country_references_evidence.csv`
(27 documentary evidences, joined on `evidence_id`). They feed the "Reference Countries" tab of the M3 page.

## Provenance
- Produced by the M3 group; first received from `origin/main_1`, commit `0a0f1af`
  (`scripts/M3/Country_References/`). The originals in that folder are not modified.
- The version in this folder carries the updated `country_references.csv` received from the M3 group on
  4 December 2026: only `limits_fr` changed (14 rows); `country_references_evidence.csv` is unchanged.
- The 27 original columns of `country_references.csv` and the original columns of the evidence file are the
  M3 group's text, kept as received (French text columns are never edited here).

## Columns added by the platform team
- `*_en` columns: faithful English translations of the French text columns (`role_en`, `distance_unit_en`,
  `data_evidence_en`, `transfer_conditions_en`, `limits_en`, `verified_scope_en`, `verification_todo_en`;
  in the evidence file `passage_en`, `supports_en`, `limit_en`, `printed_page_en`).
  When a French column is updated, its `_en` column must be re-translated.
- `passage_language` (evidence file): language of the original `passage` (`fr`, `es`, `ro`, `tr`, `en`).
- `passage_type` (evidence file): `quote` or `summary` (EV-026 and EV-027 are summaries, not direct quotes).
- `printed_page_en` (evidence file): English rendering of `printed_page`.

## Display rules (M3 page)
- Counters are computed from the files; nothing is hard-coded.
- Only `VERIFIED` rows are references; `REJECTED` rows are shown apart with their reason; `CANDIDATE` means
  "not yet decided". The footer shows `run_status` (one value for the whole file), never the per-row `status`.
- `verification_todo_*` is an internal team note and is not displayed.

## Rule for the RAG / assistant (not wired yet)
The assistant does not read these files today. If it ever does:
- cite only `VERIFIED` rows, always with the document title and the page (`pdf_page` / `printed_page`);
- reproduce the "verified / not verified" wording from `verified_scope_*`;
- never write that a country "succeeded" or "achieved" a target: a plan proves a target, not an outcome.
