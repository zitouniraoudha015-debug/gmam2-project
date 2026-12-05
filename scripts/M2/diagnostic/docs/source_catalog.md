# TEI Source Catalog

This is a human-readable companion to `configs/sources.yaml` /
`outputs/source_registry.csv`. For the authoritative machine-readable
version, use those files — this document may lag behind them.

All sources below have `status: PLANNED`. None are implemented. All
`expected_start` values are `TO_VERIFY`. All `robots_txt_status` values are
`TO_CHECK` until the fetch layer actually performs the check at runtime.

## Climate (reliability tier 2, except where noted)

| Source | Access | Auth | Notes |
|---|---|---|---|
| NASA POWER | API | none | Public domain; good baseline |
| Open-Meteo Historical | API | none | Precedent already used elsewhere in repo (data/dhia/openmeteo) |
| ERA5 (Copernicus CDS) | API | free_key | Optional per spec; heavier client (cdsapi) |
| NOAA GHCN | FILE_DOWNLOAD | free_key | Station coverage in Tunisia unverified |

## Economic (reliability tier 1–2)

| Source | Access | Auth | Notes |
|---|---|---|---|
| World Bank API | API | none | Cross-check vs data/dhia/worldbank before re-fetch |
| IMF SDMX | API | none | |
| ILOSTAT | API | none | |
| FRED | API | free_key | Mostly global benchmark series, not Tunisia-specific |

## Energy markets (reliability tier 1)

| Source | Access | Auth | Notes |
|---|---|---|---|
| World Bank Pink Sheet | FILE_DOWNLOAD | none | Monthly XLSX |
| EIA Open Data | API | free_key | Cross-check vs data/salim/.../eia_international_raw.csv |

## Events discovery (reliability tier 2–3)

| Source | Access | Auth | Notes |
|---|---|---|---|
| GDELT DOC 2.0 | API | none | Discovery only, not verification |
| GDELT GKG | FILE_DOWNLOAD | none | Large files; selective download needed |
| Media Cloud | API | free_key | |
| Wayback CDX | API | none | Recovery/verification of historical page state |
| Common Crawl CC-News | FILE_DOWNLOAD | none | Large dataset |
| ACLED | API | free_key | Validation of political/social events, tier 2 |

## Local sources — no API (reliability tier 1 for official, 3 for press)

| Source | Access | Notes |
|---|---|---|
| INS Tunisia | SCRAPER | Official statistics |
| BCT | SCRAPER | Monetary/financial statistics |
| STEG | SCRAPER | Announcements/tariffs/outages (event signal, not primary electricity data) |
| Ministry of Industry/Mines/Energy | SCRAPER | URL TO_VERIFY |
| JORT | SCRAPER | Official gazette; likely needs PDF parsing |
| Tunisian newspapers (fr/ar) | SCRAPER | Specific outlets TO_VERIFY |

## Reliability hierarchy (documented, not universal truth)

1. Official primary/statistical institutions (INS, BCT, World Bank, JORT).
2. International institutions and scientific datasets (NASA POWER,
   Open-Meteo, ERA5, IMF, ILOSTAT, FRED, ACLED).
3. Established news agencies (GDELT/Media Cloud discovered articles from
   major outlets).
4. Credible specialized publications (not yet populated — add entries as
   identified).
5. Others needing verification (individual blogs, unverified social media,
   etc. — not yet populated).

Reliability tier reflects documentation/provenance quality, not a claim
that higher-tier sources are always correct for a specific fact.
