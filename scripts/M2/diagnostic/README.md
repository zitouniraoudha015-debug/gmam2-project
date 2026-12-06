# TEIP · Module M2: Diagnosis of Tunisian Electricity Anomalies

This module explains **why** specific months in Tunisia's electricity consumption and production series look abnormal. It takes the anomalous months found by M2 (STL decomposition, robust z-score and Isolation Forest, fused), groups them into episodes, and links each episode to external factors: climate, economy, conflict, calendar, press and institutional documents, and manually verified operational events. The output is one dossier per episode.

> **Read this first.** Results are **associations between anomalies and external factors, not proof of causality.** "Unexplained" does not mean "no cause": power-plant outages, maintenance, gas supply and grid incidents are not in any dataset yet. Figures quoted in this file come from a working copy of the project and must be confirmed against your latest full run.

## Contents

1. [What the module does](#1-what-the-module-does)
2. [Setup](#2-setup)
3. [Collecting the data (scrapers, APIs and manual inputs)](#3-collecting-the-data)
4. [Generating the reports](#4-generating-the-reports)
5. [Optional: LLM narratives](#5-optional-llm-narratives)
6. [Inputs and outputs](#6-inputs-and-outputs)
7. [Snapshot of results](#7-snapshot-of-results)
8. [Limitations and next steps](#8-limitations-and-next-steps)
9. [Troubleshooting](#9-troubleshooting)
10. [Project rules](#10-project-rules)

## 1. What the module does

- **Episode:** consecutive anomalous months of the same series. 79 flagged months (2011-2025) become 52 episodes (29 consumption, 23 production).
- **Analysis window:** the episode's months plus the 2 months before, to capture longer-term causes.
- **Statistics:** permutation tests with Holm correction, plus a sensitivity test that re-runs the analysis excluding 2020-2023.
- **Evidence retrieval (RAG):** hybrid retrieval over a deduplicated store of about 31,000 press and institutional documents, using Qwen3-Embedding-0.6B (or a fast lexical hash embedder).
- **CSV-first:** every step reads and writes reproducible CSV/JSONL files. No database.

```
Sources -> Acquisition (data/raw, immutable) -> Transformation (data/interim, data/processed)
        -> Analysis (attribution tests, RAG, operational events) -> Reports (outputs/)
```

## 2. Setup

Run everything from `scripts\M2\diagnostic` with a dedicated virtual environment activated.

```powershell
cd scripts\M2\diagnostic
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# GPU build of PyTorch (CUDA 12.8) for Qwen embeddings
python -m pip install torch --index-url https://download.pytorch.org/whl/cu128
python -m pip install sentence-transformers pypdf

copy .env.example .env      # then fill in only the keys you have
```

Python 3.11 is used. Without a CUDA GPU the embedder falls back to CPU automatically (set `TEI_EMBEDDING_DEVICE=cpu` to force it).

### Environment variables (`.env`)

Never commit a real `.env`. `.env.example` is the authoritative list; exact key names for the data APIs are `TO_VERIFY` against it.

| Variable | Used for | Needed when |
|---|---|---|
| FRED API key | Brent oil price | Acquiring FRED data |
| EIA API key | Energy data | Using EIA |
| Media Cloud API key | Tunisian national press titles | Acquiring Media Cloud data |
| `TEI_USER_AGENT` | Identifies the client on every HTTP fetch and scrape | Any fetch |
| `TEI_EMBEDDING_PROVIDER` | `local` | `--embedder qwen` |
| `TEI_EMBEDDING_MODEL` | `Qwen/Qwen3-Embedding-0.6B` | `--embedder qwen` |
| `TEI_EMBEDDING_DEVICE` | `cuda` or `cpu` | Optional |
| `TEI_LLM_BASE_URL`, `TEI_LLM_MODEL`, `TEI_LLM_API_KEY` | Optional LLM narratives | Only with `--narrative` |

Open-Meteo and NASA POWER need no key. Missing keys reduce functionality (that source is reported as failed or skipped); they must not crash the run.

## 3. Collecting the data

Each source returns an explicit status. A failure is reported as a failure and never counted as success. Raw files in `data/raw/` are immutable once written.

### 3.1 Overview of sources

| Source | Method | Key? | Lands in | Notes |
|---|---|---|---|---|
| M2 fusion output | Local files from earlier M2 steps | No | read in place | Anomaly list and STL output, see 3.2 |
| Open-Meteo (ERA5) | REST API | No | `data/raw/` | 6 sites: Tunis, Sfax, Sousse, Gabès, Gafsa, Tozeur; 1991-2026 |
| NASA POWER | REST API | No | `data/raw/` | Cross-check of climate (correlation 0.998 with Open-Meteo) |
| FRED | REST API | Yes | `data/raw/` | Brent price, daily aggregated to monthly |
| World Bank Pink Sheet | **Manual download** (XLSX) | No | `data/raw/pink_sheet.xlsx` | Monthly gas (Europe) and coal (Australia) |
| World Bank / IMF DataMapper | REST API | No | `data/raw/` | GDP, inflation, unemployment, current account; annual only |
| ACLED | **Manual CSV export** | Account | `data/raw/acled_tunisia.csv` | The API returns 403 depending on account tier |
| Google News RSS | RSS scraping | No | `data/raw/news/articles.jsonl` | French and Arabic headlines per episode window |
| Media Cloud | API (official client) | Yes | `data/raw/news/articles.jsonl` | Collection "Tunisia - National" |
| STEG, BCT, INS, Ministry of Energy | Document scraping (PDF/HTML) | No | `data/raw/` | Partial; PDF text extraction needs `pypdf` |
| Islamic calendar | Computed (tabular) | No | n/a | Ramadan and Eid, accurate to +/- 1-2 days |
| Public-policy events | Manual list (14 rows) | No | reference file | Not yet verified against the JORT |
| Operational events | CSV entered after review | No | `data/reference/operational_events.csv` | See 4.3 |
| GDELT DOC 2.0 | not used | n/a | n/a | Searches only cover about the last 3 months and returns 429 errors |

### 3.2 M2 inputs (local files)

These come from earlier M2 steps and are read-only:

- `..\fusion\output\liste_anomalies_a_diagnostiquer.csv`: anomalous months (series, month, status confirmed/candidate, priority, STL z and robust z)
- `..\STL_decomposition\output`: `consumption\` and `production\` `detector_stl.csv`, used as the comparison baseline for ordinary months

### 3.3 Running the API and scraping acquisition

The acquisition code lives in `src/acquisition` and `src/fetch`. It uses `requests`, `feedparser`, retries, waits after HTTP 429, honours `robots.txt` and applies a per-domain rate limiter.

**The exact command-line entry points are `TO_VERIFY`.** The design lists `acquire-numerical` and `acquire-news` commands, but earlier documentation marked them as not implemented, so confirm what actually runs in your checkout. These commands help you find it:

```powershell
# list runnable acquisition/fetch modules
dir src\acquisition
dir src\fetch

# find scripts with a command-line interface
Select-String -Path src\**\*.py, scripts\*.py -Pattern "argparse|__main__" | Select-Object Path -Unique

# see what the CLI offers
python src\cli.py --help
```

Fill in the table below once you know them, and commit the result so the next person does not have to search:

| Source group | Command (run from `scripts\M2\diagnostic`) |
|---|---|
| Climate (Open-Meteo, NASA POWER) | `TO_VERIFY` |
| Economy (FRED, Pink Sheet, World Bank, IMF) | `TO_VERIFY` |
| Press (Google News RSS, Media Cloud) | `TO_VERIFY` |
| Institutional documents (STEG, BCT, INS, Ministry) | `TO_VERIFY` |

### 3.4 Manual / local inputs

Place these files by hand; no scraper produces them.

1. **ACLED:** export the Tunisia data (aggregated by week and region) as CSV and save it as `data\raw\acled_tunisia.csv`. Dates are expected as dd/mm/yyyy.
2. **Pink Sheet:** download the World Bank Commodity Price Data (Pink Sheet) monthly XLSX and save it as `data\raw\pink_sheet.xlsx`.
3. **Press coverage file:** `data\processed\mediacloud_coverage_by_year.csv` (articles per year, all and thematic).
4. **Operational events:** see 4.3.

### 3.5 Offline / test mode

For runs with no network, use the testing config. It uses local fixtures and mocked APIs, and writes only to `data/test/` and `outputs/test/`:

```powershell
python src\cli.py audit --config configs\testing.yaml
pytest tests\ -v
```

## 4. Generating the reports

Run the steps in this order from `scripts\M2\diagnostic` with the virtual environment active.

### 4.1 Build the attribution tables and the evidence store

```powershell
python scripts\build_attribution.py ..\fusion\output\liste_anomalies_a_diagnostiquer.csv ..\STL_decomposition\output
```

Writes the episodes and windows, the climate, economic and ACLED monthly indices, the per-episode evidence levels, the per-class tests and `data\interim\evidence_store.jsonl` (rebuilt on every run).

### 4.2 Sensitivity test

```powershell
python scripts\attribution_sensitivity.py ..\fusion\output\liste_anomalies_a_diagnostiquer.csv ..\STL_decomposition\output
```

Re-runs the tests for all years, before 2020, after 2023 and excluding 2020-2023, and writes `attribution_sensitivity.csv`. This is what shows that gas is a period effect.

### 4.3 Operational events (review loop)

Only events marked **verified** change an episode's evidence level.

```powershell
python scripts\operational_events.py worksheet
# open the generated worksheet, research each episode (STEG, Ministry, ONE, Med-TSO),
# fill in the events and mark the verified ones, then:
python scripts\operational_events.py import
```

The imported file is `data\reference\operational_events.csv`. The worksheet location is `TO_VERIFY`. If evidence levels do not change after the import, re-run steps 4.1 and 4.4.

### 4.4 Per-episode dossier report

```powershell
# recommended: Qwen3 embeddings on GPU
python scripts\build_episode_report.py --embedder qwen --top-k 10

# fast version without a model (lexical hashing), for tests
python scripts\build_episode_report.py --embedder hash --top-k 8
```

| Flag | Default | Meaning |
|---|---|---|
| `--embedder {hash,qwen}` | `hash` | Retrieval embeddings; `qwen` is multilingual FR/AR/EN |
| `--top-k N` | `8` | Retrieved evidence records per episode |

Each dossier combines: the statistical evidence level and Holm-adjusted tests (with `PERIOD_CONFOUNDED` labelling when an association does not survive excluding 2020-2023), climate, economic, ACLED and Ramadan/Eid context, policy and operational events, the most relevant press and document records for the window, and explicit source links. A data-coverage section shows episodes against evidence per year and source.

If `data\interim\evidence_store.jsonl` is missing, the script warns and falls back to raw news only. Run step 4.1 first.

### 4.5 Full run in one go

```powershell
python scripts\build_attribution.py ..\fusion\output\liste_anomalies_a_diagnostiquer.csv ..\STL_decomposition\output
python scripts\attribution_sensitivity.py ..\fusion\output\liste_anomalies_a_diagnostiquer.csv ..\STL_decomposition\output
python scripts\operational_events.py import     # only after the review is done
python scripts\build_episode_report.py --embedder qwen --top-k 10
```

## 5. Optional: LLM narratives

Adds a short, cached, prose summary to each dossier. It is **off by default** and needs `llm_narrative.py` in `src\event_analysis\` plus the `--narrative` / `--max-llm-calls` patch applied to `build_episode_report.py`. At the time of the project document, LLM extraction was not active because the account had no credits.

```powershell
python scripts\build_episode_report.py --embedder qwen --top-k 10 --narrative
```

- Configured by `TEI_LLM_BASE_URL`, `TEI_LLM_MODEL`, `TEI_LLM_API_KEY` (any OpenAI-compatible endpoint; OpenRouter by default).
- The model only writes prose, uses only the dossier and the numbered sources, avoids causal wording, and never changes the evidence level.
- Results are cached per episode in `outputs\narrative_cache.json`. On a 401, 402, 403 or 429 response, narratives are disabled for the rest of the run and the report is still written.
- OpenRouter free models (IDs ending in `:free`) have a small daily request limit unless credits are purchased. Check current limits on openrouter.ai.

## 6. Inputs and outputs

**Inputs**

| File | Content |
|---|---|
| `liste_anomalies_a_diagnostiquer.csv` (M2 fusion) | Anomalous months with status, priority and z-scores |
| `consumption\` and `production\` `detector_stl.csv` | STL output and baseline of ordinary months |
| `data\raw\acled_tunisia.csv` | ACLED export aggregated by week and region |
| `data\raw\pink_sheet.xlsx` | Monthly gas and coal prices |
| `data\raw\news\articles.jsonl` | Collected headlines (read-only) |
| `data\processed\mediacloud_coverage_by_year.csv` | Annual press coverage |
| `.env` | API keys (never in code) |

**Outputs**

| File | Content |
|---|---|
| `data\processed\anomaly_episodes.csv`, `anomaly_windows.csv` | 52 episodes and their window months |
| `climate_monthly_index.csv` | Temperature, DJC/DJF (base 18 °C), hot days (Tmax >= 38 °C), rainfall and anomalies vs the 1991-2020 normal |
| `economic_monthly_index.csv`, `economic_annual.csv` | Monthly energy markets; annual macro (projections flagged) |
| `acled_monthly_index.csv` | Monthly conflict index |
| `attribution_episodes.csv`, `attribution_class_tests.csv`, `attribution_sensitivity.csv` | Evidence level per episode; tests per class; per-subperiod tests |
| `data\interim\evidence_store.jsonl` | Unified evidence store (about 31,000 documents) |
| `data\reference\operational_events.csv` | Reviewed operational events, verified or not |
| `outputs\episode_influence_report*.md` | Final report: one dossier per episode |
| `outputs\anomaly_attribution_report.md` | Statistical summary |

The project document names the final report `episode_influence_report_qwen.md` (and `_hash.md`), but the `build_episode_report.py` version supplied to me writes `outputs\episode_influence_report.md`. Check which name your copy produces.

## 7. Snapshot of results

Snapshot from a working copy; confirm with the latest full run.

- **Severity (M2 fusion):** consumption has 1 confirmed, 8 strong, 15 moderate and 5 weak episodes; production has 9 confirmed, 10 moderate and 4 weak.
- **Tests (Holm-adjusted, all months):** gas is significant for consumption (p = 0.005) and production (p = 0.038); weather stress is significant for production (p = 0.001). Weather, oil, conflict and Ramadan/Eid for consumption, and oil, conflict and Ramadan/Eid for production, are not significant.
- **Gas is a period effect:** excluding 2020-2023, the gas link disappears (consumption p = 1.000, production p = 0.246), because both anomalies and gas prices are extreme in 2020-2023. It is used as a period indicator, not an explanation. The "since 2023" scenario rests on only 6 and 10 months and is unreliable.
- **Weather and production:** the link remained significant in all four scenarios in one trial on the project snapshot. To be reconfirmed.
- **Coverage:** climate and oil cover 52 of 52 episodes, ACLED 45 of 52, usable press 47 of 52. At the last audit, 21 of 52 episodes were still unexplained (before gas and operational events were added).

## 8. Limitations and next steps

**Limitations**

- 2011-2012 has no usable digitised press and no ACLED data (5 episodes without media evidence); press is thin before 2016.
- Press is **headlines only**, ranked by relevance and not verified.
- No operational data (outages, maintenance, gas supply, grid incidents).
- Only 52 episodes: a non-significant factor is not proven to have no effect.
- GDP, inflation and unemployment are annual and give context only; they are never spread across months.
- ACLED is aggregated by week and region, without event descriptions.
- The 14 policy events are not verified against the JORT.
- The climate normals (1991-2020) and z-scores use the full history. Before using these variables in a forecast they must be recomputed without future information (refit STL inside each training fold).

**Next steps**

- Enter operational events for the 18 confirmed and strong episodes from official sources (STEG, Ministry, ONE, Med-TSO).
- Generate the final report with Qwen3 on GPU and review the confirmed and strong dossiers.
- Extract text from institutional PDFs (`pypdf`) to enrich the evidence store.
- Move constants (climate sites, thresholds, sensitivity years) into YAML config files.
- Verify policy events and dates against the JORT.
- Align exports with the design's CSV contract (`weather_monthly.csv`, `macro_annual.csv`, `run_manifest.json`).
- Integrate the retained variables (weather, calendar, lags) into M1 and measure the out-of-sample gain.

## 9. Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| `can't open file '...\scripts\build_episode_report.py'` | Wrong folder. Run from `scripts\M2\diagnostic`, or locate the file with `Get-ChildItem -Recurse -Filter build_episode_report.py` |
| `(.venv)` shown but a WindowsApps Python path in the error | The venv is not really used. Run `.\.venv\Scripts\python.exe ...` or re-run `Activate.ps1` |
| `evidence_store.jsonl not found` warning | Run `build_attribution.py` first; the report otherwise uses raw news only |
| `Missing data\processed\...csv` | Run `build_attribution.py` (and `attribution_sensitivity.py`) |
| ACLED API returns 403 | Expected on some account tiers. Use the manual CSV export (3.4) |
| HTTP 429 from an API | Rate limit. The client waits and retries; rerun later if it persists. GDELT is not used for this reason |
| CUDA not available / out of memory | `TEI_EMBEDDING_DEVICE=cpu`, or `--embedder hash` |
| PDFs give no text | `python -m pip install pypdf` |
| LLM returns 402 or 429 | No credits or free limit reached. Use a `:free` model, add credits, or rerun later; cached narratives are kept |

## 10. Project rules

- Raw data (`data/raw`) is immutable; derived files go to `data/interim` and `data/processed`, reports to `outputs`.
- Everything outside the project folder (including M1/M2/M3 exports) is read-only input. M2 code is never imported; only its output files are read.
- No hard-coded machine paths and no API keys in source code.
- Nothing is invented: unknown values are `UNKNOWN` or `TO_VERIFY`, and a missing covariate gives a partial or unavailable status rather than zeros.
- Annual series are never repeated as if they were twelve independent monthly values.
- A failed step is reported as failed.