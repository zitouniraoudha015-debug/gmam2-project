.PHONY: all panel kpis dashboard test serve clean install api web build
PY ?= python3

all: panel kpis dashboard test      ## rebuild the data from data/raw and run all checks (data + API)

panel:                              ## raw files -> data/processed/tunisia_energy_panel.csv
	$(PY) -I src/build_panel.py

kpis: panel                         ## panel -> kpis_annual.csv + kpi_summary.json
	$(PY) -I src/compute_kpis.py

dashboard: kpis                     ## kpi_summary.json -> dashboard/data/kpis.js
	$(PY) -I src/export_dashboard.py

test:
	$(PY) -m pytest -q

install:                            ## Python and Node dependencies
	pip install -r requirements.txt -r backend/requirements.txt
	cd frontend && npm install

api:                                ## FastAPI on http://localhost:8000 (docs at /docs)
	uvicorn backend.app.main:app --reload --port 8000

web:                                ## React dev server on http://localhost:5173 (needs `make api` running)
	cd frontend && npm run dev

build:                              ## production React build; the API then serves it at http://localhost:8000/
	cd frontend && npm run build

serve:                              ## optional: http://localhost:8000/dashboard/
	$(PY) -m http.server 8000

clean:
	rm -f data/processed/*.csv data/processed/*.json dashboard/data/kpis.js
