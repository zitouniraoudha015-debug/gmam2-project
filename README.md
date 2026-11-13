# TEIP — Energy Intelligence Platform (prototype v0.3)

**UPGRADING AN EXISTING COPY? Read [`DELETE_OLD_FILES_FIRST.md`](DELETE_OLD_FILES_FIRST.md) before copying anything.**


A **React + TypeScript + Vite + ECharts** prototype interface and **FastAPI** backend with versioned CSV/JSON artifacts, four independent model package interfaces, a grounded-assistant integration boundary, and report scaffolding. **No database, accounts, or Settings page.**

> **Demo safety:** All supplied energy figures are synthetic, labeled `DEMO / NOT OBSERVED`. No prediction or optimization is represented as scientifically validated. M1–M4 production execution needs real group deliverables; scenario optimization and RAG do not hallucinate missing outputs.

## Run locally

Requires Python 3.11+ and Node.js 20+.

Terminal 1:
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload --port 8000
```

Terminal 2:
```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**. API docs at **http://localhost:8000/docs**. The Vite proxy sends `/api` calls to FastAPI. No `.env` is required to browse the demo.

## Project structure

- `frontend/`: nine screens (Overview, Model hub, M1, M2, M3, M4, Reports, Assistant, Data & Results). Shared components and readable TypeScript/CSS, plus the matching energy illustrations from the supplied UI reference.
- `backend/app/api/`: HTTP route endpoints.
- `backend/app/services/`: CSV reading, manifests, and integration interfaces.
- `models/m1_forecast`, `m2_anomalies`, `m3_benchmark`, `m4_optimization`: standalone pipelines with explicit placeholders for real implementations.
- `data/validated/`: seven fully synthetic CSV demo datasets (96 demand/forecast months, anomalies, countries, mix, balance, forecast metrics, scenarios).
- `artifacts/runs/`: run JSON manifests and published CSV outputs (created at runtime).
- `documents/source_pdfs/`: put original STEG and verified country evidence here.
- `docs/COMPLETE_ARCHITECTURE.md`: detailed architectural blueprint.

## Design preview (v0.2)

The front end now renders real charts from the local synthetic CSV files rather than blank placeholders:

- Dashboard: KPI cards, the monthly demand/forecast time series and interval, model access tiles, energy balance, country bar charts, run overview, and quick actions.
- M1: forecasting with an interval, a working illustrative what-if API form, metric table and energy-mix donut.
- M2: flagged anomaly dots, severity donut and detailed alert table.
- M3: comparison chart, CO₂ scatter and distance ranking.
- M4: clearly labelled illustrative scenario results, plus a genuine `NEEDS_INPUT` response from the unimplemented optimization backend.
- Reports: PDF builder and visible document preview.
- Assistant: message interface and source status with explicit missing-evidence responses.
- Data & Results: actual CSV inventory and run manifests.

The side decoration `⌁ ━━━ ⚡ ━━━ ⌁` has been removed and replaced with the energy landscape artwork from your chosen UI reference. There is no Settings page or authentication.

The charts are **not scientific estimates**. The pseudo-forecast and example scenarios exist to test layout only.
To regenerate synthetic CSVs deterministically, run:

```bash
python scripts/generate_demo_data.py
```

The frontend code is separated into `components/`, `hooks/`, `pages/`, `types.ts`, `lib/api.ts`, and a formatted stylesheet.

## API implementation status

| Endpoint | Prototype behavior |
|---|---|
| `GET /api/v1/health`, `/metadata`, `/dashboard`, `/forecast`, `/anomalies`, `/countries`, `/compare`, `/datasets`, `/runs`, `/demo/scenarios`, `/demo/balance` | Working file-backed synthetic demo reads |
| `POST /api/v1/whatif` | Demo-only accounting illustration; not a trained forecast. Saves run JSON and result CSV |
| `POST /api/v1/scenarios` | `NEEDS_INPUT` until real M4 assumptions, demand pathways and VERIFIED evidence are integrated |
| `POST /api/v1/assistant/chat` | Deterministic provenance-aware demonstration; no LLM or vector retrieval is falsely claimed |
| `POST /api/v1/report` | Generates a basic PDF if `reportlab` is installed; otherwise explicit integration error |

## Integrating the model teams

1. Replace demo CSVs with validated input and output CSVs following `docs/COMPLETE_ARCHITECTURE.md` and `backend/app/services/catalog.py`.
2. Implement each package's `run()` with a precise input/output contract. Do not import FastAPI inside models.
3. Create JSON run manifests with `run_id`, `dataset_version`, `model_version`, `status`, and output paths; use atomic writes.
4. M2 consumes **M1 out-of-sample** residuals; M4 requires M1 demand pathways and M3 **VERIFIED** country references.
5. Connect the assistant to verified PDFs and citations; prohibit the LLM from inventing numeric values.
6. Update frontend screens to consume published real runs instead of demo datasets.

## Tests

```bash
pip install -r backend/requirements-dev.txt
pytest -q
cd frontend && npm run build
```

The user interface and API favor clear unavailable states instead of made-up real-world results.

## Validation performed for this ZIP

The FastAPI tests and the data endpoints were executed successfully. An npm production
build could not run in the packaging environment because npm could not fetch dependencies.
On your Windows machine, once Node.js is installed, run `npm install` and `npm run build`
inside `frontend/` to validate the frontend with actual node modules.
