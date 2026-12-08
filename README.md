# WATTan — Tunisia Energy Intelligence Platform

WATTan is an energy analysis workspace for Tunisia. It brings the national power-system dashboard, monthly electricity forecasts, anomaly diagnostics, international benchmarks, and transition planning into one web app. Analysts can also ask questions with source citations or export a branded PDF from a selected dataset and period.

[Quick start](#quick-start) · [Architecture](#platform-architecture) · [Systems and models](#systems-and-models) · [Data and reproducibility](#data-and-reproducibility) · [Full setup runbook](step_by_step.md)

## What you can do

| Workspace | What it does |
| --- | --- |
| **Dashboard** | Tracks import dependence, gas fleet utilisation, load factor, electricity intensity, carbon intensity, and renewables share. |
| **M1 · Demand Forecast** | Forecasts monthly electricity demand with uncertainty bands and estimates how selected weather conditions could change a target month. |
| **M2 · Anomaly Detection** | Combines detector signals and investigates unusual periods using statistical analysis and documentary evidence. |
| **M3 · Country Benchmark** | Compares Tunisia with other countries using indicator profiles, structural and demand-trajectory similarity, historical shocks, elasticity, and seasonality. |
| **M4 · Optimization** | Simulates or optimizes energy scenarios and lets an analyst approve an agent-proposed formulation before solving it. |
| **Energy Assistant** | Routes energy questions to a general explanation or a source-grounded answer with citations. |
| **Report Generation** | Exports historical analysis, electricity forecasts with an optional weather scenario, and country comparisons as PDFs generated locally. |
| **Data & Results** | Browses the local data inventory, model artifacts, and saved run metadata. |

## Quick start

Run these commands from the repository root with Docker Desktop running in Linux container mode. If the project still needs data preparation, training, diagnosis or indexing, use the [full runbook](step_by_step.md).

```powershell
if (-not (Test-Path -LiteralPath .env)) { Copy-Item .env.example .env }
docker compose up -d --build --wait wattan
docker compose ps
Invoke-RestMethod "http://127.0.0.1:8080/healthz"
```

Open [WATTan](http://localhost:8080) or the [API reference](http://localhost:8080/docs). Compose serves the built React app and FastAPI from one container, loads settings from the local `.env`, and mounts the repository's `data/` directory at `/app/data`. The service binds to localhost by default. See the [Docker notes](DOCKER.md) and [local development commands](step_by_step.md#1-prepare-the-repository-and-python-environment).

## Platform architecture

```mermaid
flowchart LR
    UI["React workspace"] --> API["FastAPI"]
    API --> Models["Dashboard, M1–M4 and PDF pipelines"]
    API --> Assistant["Energy Assistant"]
    Models <--> Data["Local inputs and run artifacts"]
    Assistant <--> Data
```

Vite builds the TypeScript frontend. FastAPI exposes the models and serves the production frontend in Docker. Python pipelines exchange CSVs and report artifacts through `data/`. M4 saves planning records as JSON. The Energy Assistant uses SQLite for chunks and ChromaDB for vectors. Analytical results include source or run metadata where the producing module supplies it.

## Systems and models

### Dashboard

```mermaid
flowchart LR
    Source["Annual energy, macro and peak series"] --> Panel["Tunisia energy panel"]
    Panel --> KPIs["Six dashboard indicators"]
    KPIs --> Views["API, charts and historical PDFs"]
```

The dashboard combines curated annual inputs under `data/main_dashboard/`. It publishes the annual panel and KPI data under `data/models_output/main_dashboard/`. The PDF pipeline calls the same panel builder and KPI formulas for the years the reader selects. [Dashboard pipeline](models/main_dashboard/pipeline.py)

### M1 · Forecast and weather What-If

```mermaid
flowchart LR
    CSV["Monthly demand and weather data"] --> Base["Ensemble v2 forecast"]
    CSV --> Fit["Chronological weather-model evaluation"]
    Fit --> Scenario["Weather response and factor impacts"]
    Base --> Results["Baseline, intervals and adjusted target"]
    Scenario --> Results
```

M1 forecasts from `data/models_input/m1/master_monthly.csv` and publishes its latest time series to `data/models_output/m1/forecast_chart.csv`. The weather model evaluates candidate fits on chronological splits and stores a versioned model bundle. Scenario analysis can adjust temperature, cooling and heating degree days, heatwave days, and precipitation. The weather engine estimates a change for the target month, which M1 applies to the baseline forecast. Multi-factor contributions are conditional model estimates. [Forecast pipeline](models/m1_forecast/pipeline.py) · [What-If engine](models/m1_forecast/whatif_engine/main.py)

### M2 · Detection and diagnostic evidence

```mermaid
flowchart LR
    Series["Consumption, production and residuals"] --> Detectors["Isolation Forest, robust STL and robust Z"]
    Detectors --> Fusion["Fused anomalies and episode windows"]
    Evidence["Policy records, context and collected evidence"] --> Diagnosis["Attribution analysis and diagnostic reports"]
    Fusion --> Diagnosis
```

M2 can refresh fusion from saved outputs, refit selected detectors, or rerun the full detector workflow. The diagnostic pipeline builds episode windows from the fused months, tests candidate relationships, and assembles reports using available evidence. Online collection is an explicit step. The diagnostic manifest records coverage and input hashes. Discovery results require verification before they support factual claims. [Detector runs](models/m2_anomalies/runs.py) · [Diagnostic runner](models/diagnostic/scripts/run_diagnostic.py)

### M3 · International benchmark

```mermaid
flowchart LR
    Data["Country indicator and monthly demand datasets"] --> Profile["Country profiles and benchmark window"]
    Profile --> Similarity["Structural and trajectory similarity"]
    Similarity --> Dynamic["Dynamic benchmark"]
    Dynamic --> Outputs["Published benchmark and supporting tables"]
```

M3 publishes country profiles and comparable indicator statistics, similarity outputs with PCA and stability checks, and dynamic benchmark tables for shocks, elasticity, seasonality, and past forecast errors. Its published country benchmark provides context to M4. The PDF comparator calculates the requested shared period from M3's annual input observations, giving each selected year equal weight. [M3 pipeline](models/m3_benchmark/pipeline.py)

### M4 · Simulation, optimization, and planning agent

```mermaid
flowchart TD
    Inputs["M1 demand, reference fleet and assumptions"] --> Problem["Scenario or agent formulation"]
    Bench["M3 benchmark context"] --> Problem
    Problem --> Review{"Approval required for agent runs"}
    Review -->|Approved| Solver["Pyomo and HiGHS"]
    Solver --> Output["Strategies, trade-offs or infeasibility"]
```

The source manifest defines the files used for demand, benchmarking, the 2024 reference fleet, and technology assumptions. The standard project manifest links to M1 and M3 files in `data/models_output/`. The running API reports the effective provenance, including any manifest override. M4 can extrapolate demand beyond the last complete M1 year and labels that extension. M3 provides comparisons and target context. Costs, emission factors, and capacity factors come from separate M4 assumptions.

The Scenario Builder allows direct simulation and optimization. The Planning Agent requests missing inputs, shows a proposed formulation for approval, and exposes workflow progress while computing strategies. Numerical calculations use Pyomo and HiGHS. The optional LLM helps interpret and explain requests. [M4 source manifest](data/models_input/m4/sources.yml) · [Planning workflow](models/m4_optimization/agent/graph.py)

### Energy Assistant

```mermaid
flowchart TD
    Corpus["Clean energy data, shared inputs and M2 report"] --> Index["SQLite chunks and ChromaDB vectors"]
    User["Energy question"] --> Intent["Intent classification"]
    Intent -->|Data question| Retrieval["Hybrid retrieval and cited response"]
    Index --> Retrieval
    Intent -->|Conversation or general energy| Direct["Direct answer or scope message"]
```

The corpus includes the RAG datasets and energy-balance workbook, shared M1–M3 input tables, and the selected M2 episode report. Indexing records sources and locations. The application can use embedding similarity and lexical scoring to retrieve supporting chunks. The chat interface streams answers and displays references. OpenRouter provides the integrated chat and intent models. The indexing CLI also supports deterministic hashing vectors for offline index tests. [Corpus configuration](models/RAG/rag/corpus_paths.py) · [Assistant API integration](backend/app/services/assistant_chat.py)

### Report Generation

```mermaid
flowchart LR
    Form["Report type, period and parameters"] --> Validate["Coverage and parameter validation"]
    Validate --> Compute["Dashboard, M1 or M3 data analysis"]
    Compute --> PDF["ReportLab PDF and JSON manifest"]
    PDF --> Browser["Preview and download"]
```

Reports contain WATTan branding, charts, tables, and sources. Historical reports use the dashboard calculations. Forecast reports can include target-month weather responses and per-factor contributions. Comparisons use annual M3 observations for years shared by Tunisia and the selected peers. PDF generation runs locally and requires no LLM or external inference API. [Reporting pipeline](models/report_generation/pipeline.py)

## Data and reproducibility

| Location | Role |
| --- | --- |
| `data/main_dashboard/raw/` and `data/main_dashboard/external/` | Curated national, international, macroeconomic, and peak-demand inputs |
| `data/models_input/` | Model-specific inputs and the M4 source manifests |
| `data/models_input/rag/` | Cleaned energy datasets and workbook corpus |
| `data/models_output/m1/`, `m2/`, `m3/`, `m4/` | Forecasts, diagnostic artifacts, benchmarks, strategy inputs and results |
| `data/models_output/rag/` | Generated SQLite chunks, Chroma collection, and index state |
| `data/models_output/report_generation/` | Generated PDFs and report manifests |

Use the full runbook to regenerate local models and indexes. Keep credentials, generated SQLite/Chroma files, and model caches outside Git. Include curated inputs or approved published artifacts only when the team has permission to distribute them. Source coverage can differ between modules. Historical values, forecast intervals, scenario estimates, and optimizer results should be interpreted with their own units, periods and provenance.

## API guide

All routes below are relative to the application origin.

| Method and path | Purpose |
| --- | --- |
| `GET /healthz` | Container HTTP health |
| `GET /api/v1/main-dashboard/data` | Dashboard data |
| `POST /api/v1/forecast/run` · `POST /api/v1/whatif` | M1 forecast and scenario execution |
| `GET /api/v1/m2/status` · `GET /api/v1/m2/diagnostic/latest` | M2 output and diagnostic run status |
| `GET /api/v1/m3/status` · `POST /api/v1/m3/refresh` | M3 status and explicit refresh |
| `GET /api/v1/m4/data/sources` · `GET /api/v1/m4/agent/info` | M4 provenance and Planning Agent information |
| `POST /api/v1/assistant/chat/stream` | Streaming Energy Assistant |
| `GET /api/v1/report-generation/options` · `POST /api/v1/report-generation/generate` | Available report parameters and PDF generation |
| `GET /api/v1/data-catalog` | Data and results inventory |

## Interpretation and maintenance

Forecasts and What-If responses support scenario exploration. Statistical associations do not establish causality, and model-based intervals carry calibration uncertainty. M2 diagnoses combine statistical signals with available evidence. M3 comparisons depend on coverage and the selected period. M4 feasibility is conditional on demand, fleet, constraints, and declared technical assumptions. Review original sources and planning assumptions before using results for operational or policy decisions.

For reproducible changes, include the input paths, parameters, run ID, and the verification commands in your pull request. The [step-by-step runbook](step_by_step.md) covers preparation, smoke tests, Docker reloads, and publishing to `main`.
