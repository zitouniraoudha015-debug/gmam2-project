# 🇹🇳 Tunisia Energy Analysis
### Understanding Tunisia's Electricity System Through Data (2000–2025)

An end-to-end data analysis project exploring the evolution of Tunisia's electricity sector through six key performance indicators (KPIs), interactive visualizations, and a dedicated web dashboard.

The project combines energy data, economic indicators, and electricity generation statistics to examine the country's electricity demand, generation capacity, energy efficiency, carbon intensity, and renewable energy transition.

---

## 📊 Project Overview

How has Tunisia's electricity system evolved over the past 25 years?

This project investigates that question by building a data pipeline that transforms raw energy and economic datasets into meaningful indicators and interactive visualizations.

**Period covered:** 2000–2025  
**Geographical focus:** Tunisia  
**Comparative analysis:** Tunisia and 12 other countries  
**Main objective:** Understand the structural changes and challenges facing Tunisia's electricity system.

## 🔍 Key Findings

The analysis focuses on six indicators:

| Indicator | 2000 | 2025 |
|---|---:|---:|
| Electricity Import Dependence | 0% | 10.4% |
| Gas Fleet Utilisation | 74.6% | 44.4% |
| System Load Factor | 75.6% | 58.8% |
| Electricity Intensity | 379 | 494 |
| Carbon Intensity | 586 | 560 |
| Renewables Share | 0.8% | 4.0% |

*Electricity intensity is measured in kWh per $1,000 of GDP. Carbon intensity is measured in g CO₂/kWh.*

### Main Observations

- **Growing import dependence:** Net electricity imports account for a larger share of demand.
- **Declining gas fleet utilisation:** Installed gas capacity has increased faster than gas generation.
- **Lower system load factor:** Peak demand has grown faster than average electricity consumption.
- **Increasing electricity intensity:** Electricity demand has grown faster than economic output.
- **Limited carbon-intensity improvement:** The carbon intensity of domestic electricity generation remains relatively high.
- **Slow renewable transition:** Wind and solar generation have increased, but renewables still represent a small share of domestic generation.

These indicators provide a quantitative overview of the evolution of the electricity system. They describe observed trends rather than establish their underlying causes.

---

## 📈 Interactive Dashboard

The project provides two dashboard implementations:

**1. React Dashboard**
- Interactive KPI cards.
- Historical trend visualizations.
- Electricity generation and consumption analysis.
- International carbon-intensity comparisons.
- Data-driven charts.

**2. Standalone Dashboard**
- Lightweight HTML, CSS, and JavaScript implementation.
- No backend installation required.
- Uses pre-generated KPI data.

---

## 🛠️ Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Data Analysis | Pandas |
| Data Visualization | React, JavaScript, CSS |
| Frontend | React 18, Vite |
| Backend | FastAPI |
| API | REST API |
| Data Storage | CSV, JSON |
| Testing | Pytest |
| Version Control | Git & GitHub |

---

## 🗂️ Project Structure

```text
gmam2-project/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── data.py
│   │   └── schemas.py
│   ├── tests/
│   └── requirements.txt
│
├── dashboard/
│   ├── assets/
│   ├── data/
│   └── index.html
│
├── data/
│   ├── raw/
│   ├── external/
│   └── processed/
│
├── docs/
│   ├── data_dictionary.md
│   ├── kpi_definitions.md
│   └── methodology.md
│
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
│
├── src/
│   ├── build_panel.py
│   ├── compute_kpis.py
│   └── export_dashboard.py
│
├── tests/
│
├── requirements.txt
├── Makefile
└── README.md
```

---

## ⚙️ Data Pipeline

The project follows a structured and reproducible data processing workflow.

```text
Raw Energy & Economic Data
           |
           ▼
    Data Preparation
     build_panel.py
           |
           ▼
   Annual Energy Dataset
           |
           ▼
      KPI Calculation
     compute_kpis.py
           |
           ▼
   Processed KPI Dataset
           |
           ▼
     Dashboard Export
    export_dashboard.py
           |
           ▼
   Interactive Dashboards
```

### Processing stages

1. **Data Preparation:** Combine electricity generation, demand, installed capacity, GDP, population, and peak demand data.
2. **KPI Calculation:** Compute six indicators for every year from 2000 to 2025.
3. **Data Validation:** Apply consistency checks and verify the calculations.
4. **Dashboard Export:** Generate structured JSON and JavaScript data for visualization.
5. **API Integration:** Expose the processed data through FastAPI.

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10–3.13
- Node.js 18+
- npm

### 1. Clone the repository

```bash
git clone https://github.com/zitouniraoudha015-debug/gmam2-project.git
cd gmam2-project
```

### 2. Install Python dependencies

```bash
python -m pip install -r requirements.txt
python -m pip install -r backend/requirements.txt
```

### 3. Install frontend dependencies

```bash
cd frontend
npm install
cd ..
```

### 4. Build the React application

```bash
cd frontend
npm run build
cd ..
```

### 5. Start the backend server

From the project root:

```bash
python -m uvicorn backend.app.main:app --reload --port 8000
```

Open the application:

- **Web Dashboard:** http://localhost:8000
- **API Documentation:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/api/health

### Alternative: Standalone Dashboard

You can also open `dashboard/index.html` directly in your browser without starting the backend.

---

## 🔌 API Endpoints

The FastAPI backend exposes the following endpoints:

| Endpoint | Description |
|---|---|
| `GET /api/health` | API health and project information |
| `GET /api/kpis` | Retrieve all six KPIs |
| `GET /api/kpis/{kpi_id}` | Retrieve a specific KPI |
| `GET /api/extras` | Retrieve additional visualization datasets |
| `GET /api/peers` | Compare carbon intensity across countries |
| `GET /api/panel` | Retrieve the annual energy dataset |

The API also supports filtering the annual panel by year:

```text
/api/panel?start=2010&end=2025
```

---

## 🧪 Testing & Validation

The project includes automated tests to ensure data consistency and API reliability.

Run the tests from the root directory:

```bash
python -m pytest -q
```

Validation covers:

- Completeness of the 2000–2025 time series.
- Missing-value detection.
- KPI formula consistency.
- Electricity generation balance.
- Renewable energy calculations.
- International comparison datasets.
- Dashboard data synchronization.
- API responses and parameter validation.

---

## 📚 Data Sources

The analysis combines datasets from several sources:

- **Ember:** Electricity generation, installed capacity, electricity demand, and power-sector carbon intensity.
- **World Bank:** GDP and population indicators.
- **STEG:** Annual peak electricity demand from annual reports.
- **Our World in Data:** Included in the source extracts for relevant energy indicators.

The repository contains cleaned data extracts and source metadata. The original datasets remain the property of their respective providers.

For more details, see `data/raw/README.md` and `docs/methodology.md`.

---

## 📖 Documentation

Additional technical documentation is available in the `docs/` directory:

- `methodology.md` — Data processing workflow and methodological limitations.
- `kpi_definitions.md` — KPI formulas, interpretations, and units.
- `data_dictionary.md` — Description of the processed datasets.

---

## ⚠️ Limitations

- Different providers may use different definitions and reporting methodologies.
- Gas fleet utilisation represents theoretical capacity utilisation, not actual plant availability.
- The system load factor combines demand and peak-demand data from different providers.
- Recent historical values may be revised by data providers.
- International comparisons use each country's latest available year, which may differ.

These limitations should be considered when interpreting the results.

---

## 📄 License

The project's code is distributed under the MIT License. Third-party datasets remain subject to their respective providers' licensing and usage conditions.

---

**Tunisia Energy Analysis | 2000–2025**

*Turning energy data into insights.*