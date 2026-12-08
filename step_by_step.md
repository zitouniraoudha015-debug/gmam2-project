# Run WATTan from setup to release

This runbook covers the order of data preparation, model execution, diagnostic collection, RAG indexing, and verification. Run commands in PowerShell from the repository root unless a working directory is shown. The examples use the Windows checkout at `C:\Users\Adam\Desktop\TEIP`.

For an existing, working data folder, start with [Docker and smoke tests](#2-start-docker-and-check-the-base-app). Run a preparation phase again whenever its upstream data or model settings change.

## 1. Prepare the repository and Python environment

```powershell
Set-Location -LiteralPath "C:\Users\Adam\Desktop\TEIP"
if (-not (Test-Path -LiteralPath .env)) { Copy-Item .env.example .env }
```

Use a Python 3.12 virtual environment for host-side preparation, or use the built container for the model commands below. The production frontend is built from the npm lockfile.

```powershell
if (-not (Test-Path -LiteralPath ".venv\Scripts\python.exe")) { py -3.12 -m venv .venv }
$py = Join-Path (Get-Location) ".venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py -m pip check
```

For local development without Docker, run `& $py -m uvicorn backend.app.main:app --reload --port 8000` from the repository root. In a second terminal run `npm ci` and `npm run dev` from `frontend/`. Vite serves the development app on port 5173 and proxies API calls to port 8000.

### Data checklist

| Required for | Input or artifact to place in the checkout |
| --- | --- |
| Dashboard and historical PDFs | Five curated CSVs under `data/main_dashboard/raw/` and `data/main_dashboard/external/steg_peak_demand.csv`. |
| M1 and local forecasts | `data/models_input/m1/master_monthly.csv`, including the weather fields for What-If. |
| M2 fusion, detector refresh and diagnosis | Existing detector outputs under `data/models_output/m2/detectors/`, detector inputs under `data/models_input/m2/`, and `data/models_input/m2/diagnostic/policy_events.csv`. |
| M3 and comparison PDFs | `data/models_input/m3/countries_energy.csv`, `countries_reference.csv`, and `demand_monthly_countries.csv`. |
| M4 | `data/models_input/m4/sources.yml` and every file it references. The standard manifest links to the M1 forecast and the M3 country benchmark outputs. |
| RAG data questions | Clean tables and workbook under `data/models_input/rag/datasets/` and `data/models_input/rag/bilan/`, the shared M1–M3 tables, and the published M2 episode report. |

Restore team-approved inputs or output snapshots before running modules that depend on them. Verify the provider and license of any data before sharing it.

### Credentials by feature

| Feature | Local `.env` settings |
| --- | --- |
| Energy Assistant chat and OpenRouter embeddings | `OPENROUTER_API_KEY`. Optional chat and classification overrides are `RAG_CHAT_MODEL` and `RAG_INTENT_MODEL`. |
| M4 wording and request interpretation | `LLM_API_KEY` and `LLM_MODEL`. M4 can use its deterministic mode without them. |
| Diagnostic network refresh | Set `TEIP_USER_AGENT` with a real contact for HTTP acquisition. Media Cloud also requires `MEDIACLOUD_API_KEY`. Configure other provider keys only for sources you use. |
| PDFs, dashboard and local model calculations | Use the relevant files from `data/`. PDF generation has no provider credential requirement. |

When running Docker, use repository-relative paths or container paths rooted at `/app` in `.env` and YAML configuration. Keep real credential values in the local `.env`. The repository template is `.env.example`.

## 2. Start Docker and check the base app

Open Docker Desktop in Linux container mode. From the repository root:

```powershell
docker compose up -d --build --wait wattan
docker compose ps wattan
$base = "http://127.0.0.1:8080"
Invoke-RestMethod "$base/healthz"
```

Open [WATTan](http://localhost:8080) and [FastAPI docs](http://localhost:8080/docs). The HTTP health endpoint confirms the app is running. The module checks below confirm data readiness. If startup fails, run `docker compose logs --tail 100 wattan`.

The rest of the model commands use `docker compose exec` so the mounted data and the dependencies match the running app. Run model refreshes one at a time and wait for each command or background job to finish before starting the next phase that uses its outputs.

## 3. Build the dashboard dataset and prepare M1

### Dashboard

```powershell
docker compose exec wattan python -m models.main_dashboard.pipeline run
Invoke-RestMethod "$base/api/v1/main-dashboard/status"
```

After a source change, add `--force` to the pipeline command. The generated files include `tunisia_energy_panel.csv`, `kpis_annual.csv`, `kpi_summary.json`, and a run manifest under `data/models_output/main_dashboard/`.

### Validate the monthly data and train What-If

```powershell
docker compose exec wattan python -m models.m1_forecast.whatif_engine.main validate
docker compose exec wattan python -m models.m1_forecast.whatif_engine.main train
```

Check `data/models_output/m1/models/whatif_response_model_v4.joblib` and its manifest. Training evaluates candidate fits chronologically and also writes model evaluation and factor analysis tables. Retrain after updating the monthly data or changing Python/model dependencies. Use trusted model bundles, since Joblib loads Python objects.

Publish a baseline forecast from the M1 screen or from PowerShell. This example selects the tenth month after the last observed month, so it adjusts to later dataset snapshots.

```powershell
$history = Invoke-RestMethod "$base/api/v1/forecast/history"
$target = [datetime]::ParseExact(
    "$($history.last_observed_month)-01", "yyyy-MM-dd", [Globalization.CultureInfo]::InvariantCulture
).AddMonths(10)
$request = @{ year = $target.Year; month = $target.Month } | ConvertTo-Json
$forecast = Invoke-RestMethod "$base/api/v1/forecast/run" -Method Post -ContentType "application/json" -Body $request
$forecast | Select-Object run_id, model_version, target_month, horizon
```

The app publishes `data/models_output/m1/forecast_chart.csv` with observed months, forecasts and intervals. M4 uses full calendar-year coverage differently from the monthly M1 chart. Select a horizon that covers the planning dates you want M1 to supply. Test What-If in the app by changing one weather factor within its displayed range and comparing the target-month baseline and edited forecast.

## 4. Prepare M3 for international comparison

```powershell
Invoke-RestMethod "$base/api/v1/m3/status"
```

If the published benchmark is recent and matches your inputs, continue with it. To refresh, use **Refresh** in M3 or run the following command once:

```powershell
Invoke-RestMethod "$base/api/v1/m3/refresh" -Method Post
Invoke-RestMethod "$base/api/v1/m3/status"
```

The API starts a background run. Check the status again until it finishes. A partial run requires checking the step results and the availability of `data/models_output/m3/country_profiler/country_benchmark.csv`. This benchmark is the M4 context input. The report comparator uses the annual source observations when you choose a custom period.

## 5. Refresh M2 detectors and collect diagnostic evidence

### Generate or refresh fused anomalies

Choose one mode for the current data:

| Mode | When to use it |
| --- | --- |
| `fusion` | Existing detector outputs are ready. Recompute the combined alert table and validation. |
| `detectors` | Update robust STL and robust Z. Reuse saved Isolation Forest results, then fuse the outputs. |
| `full` | Refresh all three detectors, including the longer Isolation Forest step, then fuse. |

```powershell
Invoke-RestMethod "$base/api/v1/m2/refresh?mode=fusion" -Method Post
Invoke-RestMethod "$base/api/v1/m2/status"
```

Replace `mode=fusion` with `mode=detectors` or `mode=full` when needed, and poll `Invoke-RestMethod "$base/api/v1/m2/run"` until the background run finishes. The detector runner reads the M2 master series and can record the related M1 backtest run when its output is available. Before diagnosis, confirm that the fusion table `data/models_output/m2/fusion/liste_anomalies_a_diagnostiquer.csv`, the consumption and production STL baseline CSVs, and `data/models_input/m2/diagnostic/policy_events.csv` exist.

### Collect evidence and generate an episode report

Set the relevant provider settings in `.env` before starting network collection. If the running container predates those settings, run `docker compose up -d --force-recreate --wait wattan` first. Use a single mode below for a given run:

```powershell
# Use existing local evidence. Hash embeddings work in the standard image.
docker compose exec wattan python -m models.diagnostic.scripts.run_diagnostic --embedder hash

# Alternatively, test online collection with three episodes and Google News RSS.
docker compose exec wattan python -m models.diagnostic.scripts.run_diagnostic --embedder hash --refresh-news gnews --max-news-episodes 3

# For a full configured refresh, include institutional sources and both news sources.
# Media Cloud requires MEDIACLOUD_API_KEY.
docker compose exec wattan python -m models.diagnostic.scripts.run_diagnostic --embedder hash --refresh-institutional --refresh-news "gnews,mediacloud"
```

The runner builds episode windows, calculates attribution and sensitivity, assembles statistical outputs, and writes the evidence-based report. The optional news refresh stores article discovery records and updates the evidence store. Check discovery results and coverage before treating a source as evidence. Successful partial news requests may be retained for a retry even when the full refresh fails. The standard flow uses local hashing for M2. Qwen diagnostics are optional and require an appropriate image build and model weights. [Docker notes](DOCKER.md)

### Publish the latest report at the RAG path

Confirm M2 has finished. The diagnostic API reads its latest successful run from `latest.json`. The Energy Assistant's corpus expects a fixed file called `episode_influence_report.md` at the parent directory, so copy the report recorded in that manifest before synchronizing RAG.

```powershell
$diagnostic = "data\models_output\m2\diagnostic\diagnostic_system_output"
$manifest = Get-Content -LiteralPath (Join-Path $diagnostic "latest.json") -Raw | ConvertFrom-Json
if ($manifest.status -ne "SUCCESS") { throw "A successful M2 diagnostic run is required." }

$source = Join-Path $diagnostic $manifest.artifacts.'episode_influence_report.md'
if (-not (Test-Path -LiteralPath $source -PathType Leaf)) { throw "The published M2 report is missing." }

Copy-Item -LiteralPath $source -Destination (Join-Path $diagnostic "episode_influence_report.md") -Force
Invoke-RestMethod "$base/api/v1/m2/diagnostic/latest" |
    Select-Object status, flagged_months, episode_count, coverage
```

## 6. Chunk and embed the Energy Assistant corpus

The standard corpus reads the folders under `data/models_input/rag/`, the shared files listed in [corpus_paths.py](models/RAG/rag/corpus_paths.py), and the fixed M2 report copied in the previous step. Index in the Docker runtime if you will serve from Docker, so the stored source paths match that environment. Finish indexing before testing data questions.

**First build or full rebuild with semantic embeddings:**

```powershell
docker compose exec -w /app/models/RAG wattan python -m rag --rebuild --vector-store chroma --embedder openrouter
```

**Incremental sync after a dataset or diagnostic report change:**

```powershell
docker compose exec -w /app/models/RAG wattan python -m rag --vector-store chroma --embedder openrouter
```

The first command creates the chunk index and synchronizes the persistent Chroma collection in `data/models_output/rag/`. The incremental run updates changed chunks and their vectors. The default embedding model is `openai/text-embedding-3-small` at 1,536 dimensions. Verify the CLI's exit code and compare its SQLite chunk count with the number of stored vectors. Counts depend on the current data and report.

To check chunking without an embedding API call:

```powershell
docker compose exec -w /app/models/RAG wattan python -m rag --vector-store none
```

A lexical-only build is an indexing check. The integrated app needs both the SQLite index and a nonempty Chroma collection for evidence-backed answers. If the CLI receives HTTP 402, check the active OpenRouter key's credits and spending limit. If deliberately switching models or dimensions, back up the current index first and use the CLI's `--reset-vectors` option to rebuild the collection with matching settings.

Once indexed, open **Energy Assistant**, ask for one historical figure that exists in the corpus, and open a citation. Then ask a question about a specific M2 episode and verify the cited report matches the latest successful diagnosis.

## 7. Verify M4 inputs and generate a PDF

```powershell
(Invoke-RestMethod "$base/api/v1/m4/data/sources").provenance |
    Format-Table source, data_status, path -AutoSize
Invoke-RestMethod "$base/api/v1/m4/health"
Invoke-RestMethod "$base/api/v1/report-generation/options"
```

For M4, compare the active manifest with the files you intended to use. Review warnings or extrapolation notes. Open **Planning Agent**, submit a concrete planning objective with a period and constraints, review the proposed formulation, and approve it before checking the solver results. For a direct solver check, open **Scenario Builder** and validate or simulate a scenario.

For Report Generation, first generate a historical analysis for an available period such as 2015–2017. Confirm the PDF shows the WATTan green header, chart units, year labels, and source paths. Then try a short M1 forecast and a country comparison over years shared by the chosen countries. PDFs and manifests are written to `data/models_output/report_generation/`.

## 8. Reload Docker after changes

| Changed files | Action |
| --- | --- |
| README or this runbook | Keep the running service and run the smoke checks. |
| Input CSVs, refreshed reports, or indexes in the mounted `data/` folder | No image rebuild is needed. Rerun the affected model or index phase and verify its outputs. |
| `.env` | Run `docker compose up -d --force-recreate --wait wattan`. |
| Frontend or backend code, Dockerfile, or dependencies | Run `docker compose up -d --build --wait wattan`. |

```powershell
docker compose ps wattan
Invoke-RestMethod "$base/healthz"
docker compose logs --tail 80 wattan
```

Compose preserves mounted data when recreating the service. Keep the mounted data if you want to reuse the forecasts, diagnostics, vectors, and PDFs. [Docker Compose reference](https://docs.docker.com/reference/cli/docker/compose/up/)

## 9. Review, commit, and push to main

Before staging, rotate any credentials that were shared, keep their replacements in your local `.env`, and check that real environment files are ignored and untracked. Keep generated indexes and caches local, including the former `data/models_input/.rag_index.sqlite` and the current `data/models_output/rag/` runtime indexes.

```powershell
git status --short
git check-ignore -v -- .env data/models_input/.rag_index.sqlite data/models_output/rag/.rag_index.sqlite
git ls-files -- .env ':(glob)**/.env' ':(glob)**/.rag_index.sqlite' ':(glob)**/chroma.sqlite3'
```

If `git ls-files` prints a credential or generated-index path, pause and review how it is tracked before committing. If an ignored path is missing from `git check-ignore`, correct the ignore rule. Ignore rules do not remove files from existing commits. The relevant root `.gitignore` entries are:

```gitignore
.env
.env.*
!.env.example
/data/models_input/.rag_index.sqlite*
/data/models_output/rag/
/data/models_output/report_generation/
/data/models_output/m1/models/*.joblib
```

Stage the two documents. Stage the reviewed application changes separately using their exact paths if they are still uncommitted.

```powershell
git add -- README.md step_by_step.md
git diff --cached --name-status
git diff --cached --check
```

Review the staged list. Commit only when it contains the intended release files.

```powershell
git commit -m "Document WATTan setup, architecture, and release workflow"
git fetch origin
git status --short --branch
git log --oneline origin/main..HEAD
git log --oneline origin/main..HEAD -- .env ':(glob)**/.env' ':(glob)**/.rag_index.sqlite' ':(glob)**/chroma.sqlite3'
```

The outgoing history check matters even if the latest commit deletes an index. GitHub blocks regular Git files larger than 100 MiB. To check blobs in the proposed push:

```powershell
$large = git rev-list --objects origin/main..HEAD |
    git cat-file '--batch-check=%(objecttype) %(objectsize) %(rest)' |
    Where-Object { $_ -match '^blob ([0-9]+) ' -and [int64]$Matches[1] -gt 100MB }
$large
```

If either the sensitive-path history check or the size check returns an entry, stop before pushing and resolve it in the outgoing history. Keep the local data backup. Deleting a file in a later commit leaves the earlier blob in history. [GitHub large-file limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)

When the outgoing history is clean and reviewed:

```powershell
git merge-base --is-ancestor origin/main HEAD
if ($LASTEXITCODE -ne 0) {
    throw "origin/main has commits missing from this branch. Integrate it and rerun verification before pushing."
}
git push origin HEAD:main
```

If histories diverged, integrate the remote branch with `git merge origin/main` from your clean working branch. Resolve any conflicts, repeat the Docker checks if code changed, and review the outgoing history again. If branch protection requires a pull request, publish the reviewed branch and open a PR targeting `main`. [GitHub non-fast-forward guidance](https://docs.github.com/en/get-started/using-git/dealing-with-non-fast-forward-errors)
