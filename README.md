# TEIP — Tunisia Energy Intelligence Platform

**A CSV-powered energy intelligence platform for Tunisia: historical monitoring, electricity-demand forecasting, international benchmarking, and explainable scenario exploration.**

> **Project status — November 2026:** The Main Dashboard, M1 Forecasting & What-If Engine, and M3 International Benchmarking have been implemented and connected to the TEIP React/FastAPI application. **M4 scenario optimization (Pyomo + HiGHS engine and approval-based planning agent) is integrated at `/prediction-engine/optimization` and `/api/v1/m4` with real inputs: the M1 forecast, the M3 benchmark, the observed 2024 STEG fleet and the TEIP technology assumptions (demo inputs for tests and offline runs: `DATA_SOURCES_FILE=data/models_input/m4/sources.demo.yml`).** **M2 anomaly detection is now connected end-to-end** (saved Isolation Forest, robust STL and robust Z outputs → fusion → FastAPI → React) at `/prediction-engine/anomalies` and `/api/v1/m2`. The transversal RAG assistant is not yet integrated end-to-end. The project remains an evolving prototype, not a production-certified planning tool.

## Table of contents

1. [Vision and business value](#vision-and-business-value)
2. [What we have built](#what-we-have-built)
3. [Platform architecture](#platform-architecture)
4. [Repository layout](#repository-layout)
5. [Data architecture and reproducibility](#data-architecture-and-reproducibility)
6. [Implemented modules](#implemented-modules)
7. [Backend and frontend](#backend-and-frontend)
8. [Getting started](#getting-started)
9. [Current achievements](#current-achievements)
10. [Roadmap — M2, M4 and the transversal RAG assistant](#roadmap--m2-m4-and-the-transversal-rag-assistant)
11. [Scientific limitations and safeguards](#scientific-limitations-and-safeguards)
12. [Team and contributions](#team-and-contributions)

---

## Vision and business value

Tunisia's energy information is distributed across annual reports, monthly consumption series, international datasets, macroeconomic indicators and technical studies. TEIP aims to turn these fragmented resources into a coherent **decision-support workspace**.

TEIP is designed for **energy analysts, researchers, public institutions, utilities and policy teams** who need to:

- **Monitor** the evolution of generation, demand, import dependence, capacity use, emissions and renewables.
- **Forecast** monthly electricity demand for a selected future month, with historical context and uncertainty intervals.
- **Explore** how selected weather conditions could change predicted demand relative to a baseline.
- **Benchmark** Tunisia against comparable countries, distinguishing structural similarity from similarity in demand trajectories.
- **Understand** historical shocks and whether a demand change appears domestic or shared internationally.
- **Eventually** test feasible transition strategies, explain model results using documented evidence and generate traceable reports.

### Why it matters

| Problem | TEIP capability | Potential business value |
|---|---|---|
| Energy data are scattered across sources | Reproducible CSV pipelines and unified dashboard | Less manual reconciliation; consistent definitions |
| Demand planning is difficult | Forecast engine with historical visualization | Better planning conversations and scenario preparation |
| Policy comparisons can be arbitrary | Country profiling, clustering and stability diagnostics | Evidence-informed selection of international comparators |
| Model outputs can be opaque | Explanatory charts, factor-response analysis and run metadata | Greater transparency and auditability |
| Decisions require multiple teams and tools | A shared UI and API layer | Easier collaboration across analytical modules |

**Positioning:** TEIP provides analytical assistance; it does **not** replace official statistics, dispatch systems, causal impact studies or formal regulatory/economic assessment.

## What we have built

| Component | Purpose | State |
|---|---|---|
| **Main Dashboard** | Six core energy KPIs and interactive historical exploration | **Integrated** — real CSV pipeline + API + React page |
| **M1 — Electricity Demand Forecast** | Monthly SARIMAX baseline, backtesting and interval visualization | **Integrated** — date-driven execution through `pipeline.py` |
| **M1 — What-If Engine** | Five weather-based scenario controls and model-estimated adjustments | **Integrated** — separate response model connected to M1 baseline |
| **M3 — International Energy Benchmark** | Country profiles, similarity/PCA, shocks, seasonality and historical forecast errors | **Integrated** — pipeline + API + interactive React dashboard |
| **M2 — Anomaly Detection** | Isolation Forest + robust STL + robust Z, fused into one status per month | **Integrated** — saved detector outputs + fusion + API + React page; detectors run offline |
| **M4 — Energy Transition Scenarios** | Constrained optimization of transition plans | **Integrated (real inputs)** — M1 demand, M3 benchmark, observed 2024 STEG fleet and technology assumptions; optional LLM via `LLM_API_KEY` |
| **Transversal RAG Assistant** | Source-grounded Q&A and explanatory reports across modules | **Planned / scaffold only** — reliable document retrieval and report workflow pending |

“Integrated” means the source modules and application integrations were built and tested using available test fixtures or selected real data; it does **not** guarantee that every scientific pipeline has been fully validated against all datasets in every local environment.

## Platform architecture

```mermaid
flowchart LR
  subgraph Data[CSV and Document Sources]
    A[STEG / Tunisia data]
    B[Weather + economic data]
    C[Ember / OWID / World Bank]
    D[Reports and PDFs]
  end

  subgraph Models[Python analytical models]
    MD[Main Dashboard<br/>Six KPIs]
    M1[M1: SARIMAX Forecast<br/>Weather What-If]
    M3[M3: Country Profiling<br/>Similarity + Dynamic Benchmark]
    M2[M2: Anomaly Detection<br/>In progress]
    M4[M4: Scenario Optimization<br/>Planned]
  end

  CSV[(Versioned CSV outputs<br/>and run manifests)]
  API[FastAPI backend]
  UI[React + TypeScript<br/>Interactive dashboards]
  RAG[Transversal RAG assistant<br/>Planned]

  A --> MD
  A --> M1
  B --> M1
  C --> M3
  A --> M2
  M1 -. forecast residuals .-> M2
  M1 -. demand pathways .-> M4
  M3 -. vetted comparisons .-> M4

  MD --> CSV
  M1 --> CSV
  M3 --> CSV
  M2 -. future .-> CSV
  M4 -. future .-> CSV
  CSV --> API --> UI
  D -. future indexing .-> RAG
  CSV -. future retrieval .-> RAG
  RAG -. future service .-> API
```

**Architectural principle:** Python modules compute analytical results; **FastAPI orchestrates and exposes** those results; **React visualizes and filters** them. The UI does not invent model outputs or recalculate scientific scores. The project is deliberately **CSV-based**, with no PostgreSQL dependency.

## Repository layout

The representative project structure is shown below. Some optional M2/M4/RAG folders may not yet exist in your checked-out branch.

```text
TEIP/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   └── api/
│   │       ├── main_dashboard_routes.py
│   │       ├── m1_routes.py
│   │       └── m3_routes.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── pages/
│   │   │   ├── MainDashboardPage.tsx
│   │   │   ├── ForecastPage.tsx
│   │   │   └── M3BenchmarkPage.tsx
│   │   ├── main-dashboard.css
│   │   ├── m3-benchmark.css
│   │   └── sidebar-layout.css
│   └── package.json
├── models/
│   ├── main_dashboard/
│   │   ├── build_panel.py
│   │   ├── compute_kpis.py
│   │   └── pipeline.py
│   ├── m1_forecast/
│   │   ├── model.py
│   │   ├── pipeline.py
│   │   ├── what_if.py
│   │   └── whatif_engine/
│   ├── m3/
│   │   ├── country_profiler.py
│   │   ├── country_similarity.py
│   │   ├── dynamic_benchmark.py
│   │   ├── dynamic_benchmark/
│   │   │   ├── common.py
│   │   │   └── ...
│   │   └── pipeline.py
│   └── [m2 / m4: planned or partial components]
├── data/
│   ├── main_dashboard/
│   │   ├── raw/
│   │   └── external/
│   ├── models_input/
│   │   ├── m1/
│   │   ├── m2/
│   │   └── m3/
│   └── models_output/
│       ├── main_dashboard/
│       ├── m1/
│       └── m3/
├── README.md
└── .gitignore
```

### Local data placement

The **Main Dashboard** reads five source files from `data/main_dashboard/raw/` (`electricity_mix.csv`, `energy_tunisia.csv`, `macro_tunisia.csv`, `countries_energy.csv`, `countries_reference.csv`) and one file from `data/main_dashboard/external/` (`steg_peak_demand.csv`).

The **M1** input is `data/models_input/m1/master_monthly.csv`. The **M3** inputs include `data/models_input/m3/countries_energy.csv`, `countries_reference.csv` and `demand_monthly_countries.csv`.

Model results go to `data/models_output/<module>/` and retain the upstream CSV column definitions where possible.

## Data architecture and reproducibility

```mermaid
sequenceDiagram
  actor Analyst
  participant UI as React interface
  participant API as FastAPI
  participant P as Model pipeline.py
  participant CSV as CSV outputs / manifest

  Analyst->>UI: Select view, target month or filters
  UI->>API: Request data or start allowed run
  API->>P: Validate input / invoke pipeline
  P->>P: Read source CSVs and execute model
  P->>CSV: Save results, diagnostics and run metadata
  P-->>API: Result status / output location
  API->>CSV: Load validated output records
  API-->>UI: JSON payloads
  UI-->>Analyst: Interactive charts and tables
```

- **Source of truth:** input CSVs and their documented origin, not hard-coded frontend data.
- **Reproducible execution:** model scripts write computed CSVs and execution metadata.
- **Traceability:** where present, surfaces `run_id`, `dataset_version`, `model_version`, `status` and source filename.
- **Separation of concerns:** charts filter and visualize outputs; scientific calculations remain in model pipelines.
- **Operational refresh:** reruns are explicit when needed; frontends use saved outputs rather than retraining models on every interaction.
- **Data governance:** avoid committing secrets, sensitive data, virtual environments, or generated build files. Large data/output files should be versioned intentionally and subject to repository policy.

## Implemented modules

### Main Dashboard — operational energy overview

The landing page integrates a teammate-developed six-KPI analytical pipeline with the unified TEIP application.

| KPI | Question answered | Visualization |
|---|---|---|
| **Import Dependence** | How dependent is Tunisia on electricity imports? | Annual import/export comparison |
| **Gas Fleet Utilization** | How much of the theoretical gas-fleet output is utilized? | Utilized vs. unutilized capacity area chart |
| **System Load Factor** | How efficiently is peak electrical capacity used across years? | Historical heatmap |
| **Electricity Intensity** | How does electricity demand relate to GDP? | Interactive demand/GDP scatter |
| **Carbon Intensity** | How does Tunisia compare with international peers? | Country comparison bars |
| **Renewables Share** | What fraction of generation comes from renewable technologies? | Solar/wind/hydro/other stacked columns |

**Implemented features:** year filters, chart interactions, tooltips, PNG/CSV export, methodology notes, refreshed legends, and an explicit **Refresh Data** workflow.

**Pipeline:** `models/main_dashboard/pipeline.py` creates an annual energy panel and computed KPI files under `data/models_output/main_dashboard/`.

### M1 — Electricity demand forecasting and What-If simulation

**Forecast model.** A univariate **SARIMAX** model (`models/m1_forecast/model.py`) forecasts Tunisia's monthly electricity demand from the historical demand series. Its workflow includes a seasonal-naïve reference, chronological evaluation, forecast intervals and diagnostics.

**Dynamic UI flow:** the analyst selects a forecast **year and month** and clicks **Predict**. FastAPI calls `models/m1_forecast/pipeline.py`, which runs the forecast to the requested horizon, saves the monthly prediction series, and returns results to the frontend. The chart displays the original historical series followed by forecasted months and uncertainty bands.

**What-If Engine.** A separate demand-response model estimates **scenario adjustments** relative to the forecast baseline using five weather variables:

| Variable | Meaning | Unit |
|---|---|---|
| `temp_mean` | Mean monthly temperature | °C |
| `cdd_18` | Cooling degree days, base 18°C | degree-days |
| `hdd_18` | Heating degree days, base 18°C | degree-days |
| `heatwave_days` | Days classified as heatwave days | days |
| `precipitation_mm` | Monthly precipitation | mm |

GDP per capita and population were **removed from the scenario controls**. The engine does not claim that its conditional model responses are proven causal effects. The **SARIMAX baseline** and the **What-If demand adjustment** are separate model outputs; the app combines them transparently rather than claiming they are the same model.

Outputs are saved under `data/models_output/m1/` (forecast history, scenario predictions, contributions, charts and run records).

### M2 — Anomaly detection (fusion of three detectors)

Three detectors are run by their own scripts and their outputs are saved under `data/models_output/m2/detectors/`: **Isolation Forest** (walk-forward, on the relative forecast residual), **robust STL** (robust z of the STL residual) and **robust Z / MAD**. `models/m2_anomalies/fusion_m2.py` combines them into one status per month, separately for consumption and production:

| Status | Rule |
| --- | --- |
| Confirmed | Isolation Forest flags and at least one other detector flags |
| Candidate | At least one detector flags, without that confirmation (STL + Z pair, or a single signal) |
| No anomaly detected | No available detector flags (absence of signal, not proof of normality) |
| Not evaluable | No detector available |

An unavailable detector is never counted as "no signal". **There is no ground truth**: validation (`data/models_output/m2/fusion/validation/`) measures stability and consistency, not precision or recall, and "Confirmed" means statistical agreement, not a proven real anomaly. STL and robust Z belong to the same family, so only Isolation Forest is independent of the other two. The consumption series from 2022-04 uses a proxy series as STL input and the COVID window (2020-03 to 2020-06) is flagged; both are shown on the page.

**Execution model:** the page and API read saved files. `POST /api/v1/m2/refresh` (the "Refresh fusion" button) recomputes the fusion and its validation tables from the saved detector outputs in a few seconds; it does not re-run the detectors. The status bar warns when a detector file has changed since the last fusion.

```
data/models_output/m2/
├── detectors/   # inputs to the fusion: M2_imen/, STL_decomposition/, z_robust/
└── fusion/      # anomalies_finales_*.csv, liste_anomalies_a_diagnostiquer.csv, run_info_fusion.json, validation/
```

Tests: `py -m pytest models/m2_anomalies/tests backend/tests/test_m2_api.py`

### M3 — International energy benchmarking

M3 compares **Tunisia with 13 other countries** using an analysis window of **2010–2024**. Its purpose is **comparison, classification and historical evaluation—not future forecasting or automatic policy prescription**.

The M3 pipeline coordinates three workstreams:

| Workstream | Module | Main outputs |
|---|---|---|
| **Sarra — Country Energy Profiler** | `country_profiler.py` | `country_benchmark.csv`, `country_profiles.csv` |
| **Hajer — Country Similarity Engine** | `country_similarity.py` | `country_clusters.csv`, `similarity_ranking.csv` |
| **Rawen — Dynamic Energy Benchmark** | `dynamic_benchmark.py` + `dynamic_benchmark/common.py` | historical shock classes, GDP-demand elasticity, seasonality, forecast-error benchmarks |

```mermaid
flowchart TD
  X[Multi-country historical datasets] --> A[Country Energy Profiler]
  A --> B[Country Similarity Engine]
  A --> C[Dynamic Energy Benchmark]
  B --> D[Clusters / PCA / structural and trajectory rankings]
  C --> E[Shocks / elasticity / seasonality / forecast errors]
  D --> F[Saved M3 CSV outputs]
  E --> F
  F --> G[M3 FastAPI routes]
  G --> H[Interactive M3 dashboard]
```

**M3 dashboard currently offers five views:**

1. **Country Clusters & PCA:** interactive scatter plot with clustering colors, tooltips, country selection and stability indicators.
2. **Country Profiles:** compare countries and indicators over a common reference window.
3. **Country Similarity:** separate **structural** and **trajectory** rankings, with their different measures and units.
4. **Dynamic Benchmark:** inspect shocks, seasonal profiles and historical GDP-demand elasticity.
5. **Forecast Error Analysis:** compare historical forecast-method errors (e.g., MASE / MAPE), without presenting those backtests as future predictions.

The UI is English-language, and the separate **Reference Countries** tab was intentionally removed from the interactive dashboard. Source M3 references and documentary evidence may still be retained in the CSV workflow for future research and M4 use; they are not shown as a current UI section.

**Execution model:** M3 performs an initial full run if essential outputs are missing, loads saved results otherwise, and exposes **one Refresh action** to recompute the entire M3 chain after input changes. It records run status and avoids synthetic result fallback.

The M3 outputs follow the renamed directories:

```text
data/models_output/m3/
├── country_profiler/
├── country_similarity/
├── dynamic_benchmark/
└── app_runs/
```

## Backend and frontend

### Backend — FastAPI

FastAPI provides the bridge between model scripts, CSV outputs and the browser. Dedicated route modules handle the Main Dashboard, M1 and M3; they should be mounted in the existing `backend/app/main.py` without creating separate servers.

Representative API contracts implemented in the integration patches:

| API | Use |
|---|---|
| `GET /api/v1/main-dashboard/data` | Read integrated KPI/dashboard payload |
| `POST /api/v1/main-dashboard/refresh` | Rebuild the main dashboard from source CSVs |
| `GET /api/v1/m3/status` | Inspect M3 output/run availability |
| `GET /api/v1/m3/overview` | Read M3 overview |
| `GET /api/v1/m3/datasets/{name}` | Read model-generated M3 datasets |
| `POST /api/v1/m3/refresh` | Recompute the full M3 pipeline |
| `GET /api/v1/m2/status`, `/overview`, `/series/{consumption\|production}`, `/diagnostics`, `/performance`, `/validation/{name}` | Read M2 fusion results, detector self-tests and validation tables |
| `POST /api/v1/m2/refresh` | Recompute the M2 fusion from saved detector outputs (does not re-run the detectors) |
| M1 forecast and What-If routes | Select a target month, run the forecast and simulate factor changes |

> Exact M1 route paths should be checked against the installed `backend/app/api/m1_routes.py`, because they evolved during successive integration patches.

### Frontend — React + TypeScript

The application is built using **React, Vite and TypeScript**, with **ECharts** for interactive analytical visualizations. The current design uses an energy-inspired green palette, a collapsible left navigation panel and **no global top header**.

The app aims to provide a consistent interaction language across modules: clear controls, transparent data sources, responsive charts, hover/zoom interactions, export options and explicit handling of missing results.

### Visual navigation

```mermaid
flowchart LR
  App[TEIP React App] --> Home[Home: Six-KPI Dashboard]
  App --> M1UI[M1: Forecast + What-If]
  App --> M3UI[M3: Benchmark]
  App -. future .-> M2UI[M2: Anomalies]
  App -. future .-> M4UI[M4: Scenarios]
  App -. future .-> Assistant[Energy Assistant / Reports]
```

## Getting started

### Prerequisites

- Python 3.10+ and `pip` (use your project's supported Python version)
- Node.js with npm
- Access to the required input CSV files
- A Windows PowerShell or equivalent terminal

### 1. Install Python dependencies

From the TEIP repository root:

```powershell
py -m pip install -r requirements.txt
```

Install any additional M1 requirements specified by its model package. A project virtual environment is recommended.

### 2. Install frontend dependencies

```powershell
cd frontend
npm install
```

### 3. Start FastAPI

From the repository root, in a separate terminal:

```powershell
py -m uvicorn backend.app.main:app --reload --port 8000
```

### 4. Start React

```powershell
cd frontend
npm run dev
```

Default development URLs:

- **Dashboard:** `http://localhost:5173/`
- **M1:** `http://localhost:5173/prediction-engine/forecast`
- **M3:** `http://localhost:5173/prediction-engine/benchmark`
- **FastAPI interactive docs:** `http://localhost:8000/docs`

### Optional model CLI commands

```powershell
# From the TEIP root
py -m models.main_dashboard.pipeline run
py -m models.m1_forecast.pipeline forecast --year 2027 --month 8
py -m models.m3.pipeline run --module all
```

For M3, the normal browser workflow uses its initial run and single **Refresh** button; CLI execution is primarily for diagnostics and batch use.

> **Note:** The integration was developed from successive patches. Before deployment, validate the local branch's file imports and route registration, run `npm run build`, and verify the outputs using your actual CSV datasets. Do not silently substitute synthetic datasets for absent production inputs.

## Current achievements

The project has moved beyond a static dashboard prototype. The team has:

- Integrated a six-KPI energy dashboard from an independent teammate project into the shared TEIP frontend/backend.
- Implemented a monthly electricity forecast and user-driven target-month workflow in M1.
- Added a weather-only What-If simulation interface with five controllable factors, result storage and an explicit baseline/scenario distinction.
- Developed an M3 country-data profiler, similarity analysis (including interactive PCA), and dynamic historical benchmarks.
- Connected major analytical modules through dedicated Python pipelines and FastAPI routes rather than maintaining isolated standalone apps.
- Replaced synthetic M1/M3/main-dashboard presentation paths with model-produced CSV outputs in their respective integrated views.
- Added reproducibility features such as saved outputs, run metadata and explicit Refresh actions.
- Unified the UI with interactive charts, a collapsible sidebar and consistent visual styling.

**Validation achieved so far:** integration smoke tests have been reported for the main-dashboard pipeline, M1 routing and M3 API workflows, using synthetic fixtures and selected real M1 data. A full application-level acceptance test against all actual dashboard and M3 source data, including a production frontend build, is still required.

## Roadmap — M2, M4 and the transversal RAG assistant

### Priority 1 — M2: Anomaly Detection & Diagnostics

**Goal:** identify unusual electricity demand and provide evidence-aware diagnostics without confusing an exceptional national event with a global shock.

Planned components:

1. **Statistical detector:** robust standardized deviations on genuine **out-of-sample M1 forecast residuals**.
2. **Robust STL detector:** trend/seasonal decomposition with residual-based anomaly scoring (**prototype implemented**).
3. **Isolation Forest:** multivariate anomaly detection on carefully validated historical features.
4. **Voting / reconciliation:** a documented **two-out-of-three** detector rule, with per-detector scores.
5. **Explanation layer:** attach relevant weather, historical shocks and M3 context *after* anomaly detection; avoid unsupported causal labels.
6. **Energy-balance diagnostics:** generation/import/consumption consistency where source data permits.
7. **M2 pipeline + backend + dashboard:** run provenance, alert timelines, filterable anomalies and evidence.

Target outputs include `anomalies_tunisia.csv`, `diagnostic_alerts.csv`, `energy_balance.csv` and `evidence.csv`.

**Dependency:** a clean historical M1 out-of-sample residual series, including forecast origin and horizon, must be produced and validated before relying on statistical anomaly detection.

### Priority 2 — M4: Energy Transition Scenario Optimization

**Goal:** propose **feasible, transparent scenarios** subject to explicit goals and constraints, not just unconstrained projections.

Proposed inputs:

- M1 baseline electricity demand and scenario pathways;
- verified/carefully screened international evidence from M3;
- technology costs, capacity factors, emissions factors, investment schedules and resource constraints;
- budget, reliability, renewable and import-dependency constraints supplied by the analyst.

Proposed approach: **linear or mixed-integer linear optimization (LP/MILP)** with scenario sensitivity and feasibility checks.

Proposed outputs: `scenario_results.csv`, `investment_plan.csv`, `pareto_solutions.csv` and `constraint_checks.csv`.

**Key safeguard:** if objectives cannot be met under the constraints, M4 should report infeasibility and explain the limiting assumptions—not manufacture an optimistic outcome. The underlying numerical assumptions must be sourced and versioned.

### Priority 3 — Transversal RAG Energy Assistant & Reporting

**Goal:** enable natural-language exploration of TEIP outputs, supported by auditable evidence from both model results and external documents.

```mermaid
flowchart TD
  U[User question / report request] --> Q[Query classification]
  Q --> T[Structured CSV retrieval]
  Q --> D[Document retrieval with page metadata]
  M[Main Dashboard + M1 + M2 + M3 + M4<br/>versioned outputs] --> T
  P[STEG and official energy publications] --> D
  T --> V[Evidence and provenance validation]
  D --> V
  V --> L[Answer composition]
  L --> A[Answer with source + run references]
  L --> R[Downloadable report]
```

The assistant should:

- Route questions to the appropriate dataset or model output instead of recalculating scientific quantities in free text.
- Retrieve **versioned CSV results** with the exact module, file, run ID and applicable date/units.
- Retrieve source-document passages with **page-level citations** when PDF reports are available.
- Distinguish **observed**, **forecast**, **What-If**, **historical benchmark** and **optimized scenario** values.
- Apply strict source/verification rules for international reference claims.
- Produce traceable narrative summaries and eventually downloadable PDF reports.
- Admit insufficient evidence when no supported result exists.

The current Energy Assistant and report surfaces are **scaffolds**, not a completed source-grounded RAG system.

### Cross-cutting work before production

| Area | Remaining work |
|---|---|
| **Scientific validation** | Real-data backtests, independent holdouts, calibration, robustness tests, error analysis |
| **Data quality** | Provenance, schema contracts, missingness rules, versioned sources and update process |
| **Integration** | Complete M2/M4/RAG API and React workflows; consistent shared run metadata |
| **Execution** | Safer background jobs for long model runs, locking, cancellation and failure recovery |
| **Quality assurance** | Frontend production build, integration tests, regression tests, responsive UI testing |
| **Operations** | Structured logs, error handling, deployment configuration and maintenance guidance |
| **Documentation** | Data dictionaries, indicator definitions, assumptions and limitations for each model |

## Scientific limitations and safeguards

- **Forecasting is not causality.** M1 What-If differences are conditional model estimates; they do not by themselves demonstrate the effect of a real policy intervention.
- **Historical coverage matters.** M1's currently supplied data are relatively short for independent estimation of long-term GDP/population demand elasticities; those controls were deliberately removed from the current weather-only interface.
- **Country similarity is indicative.** M3 uses a limited number of countries; PCA positions and clustering distances are not percentages of similarity, and structural and trajectory rankings should not be conflated.
- **Provisional data are labeled.** The model should preserve and display quality, coverage and run-status metadata wherever available.
- **Historical benchmark errors are not forecasts.** M3's method comparison evaluates past performance; M1 generates future Tunisia forecasts.
- **Partial integration is not full verification.** The published repository should only claim outcomes that have been reproduced with the intended source files.
- **No fabricated fallback values.** If CSV sources, models or documents are missing, the UI should show a clear missing-data or failed-run state.



**TEIP's direction:** a single, transparent platform where energy data become **historical intelligence → predictive insight → diagnostic analysis → feasible scenarios → source-grounded explanations**.
