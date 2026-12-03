# TEIP — Tunisia Electricity Behavior Analysis Pipeline

A modular Python pipeline for analyzing, characterizing, and classifying electricity consumption behavior in Tunisia.

The project extracts statistical and temporal characteristics from monthly electricity data, investigates changes in consumption behavior, and prepares analytical features for downstream behavioral classification.

---

## 1. Project objectives

The pipeline aims to answer four main questions:

1. What are the principal statistical characteristics of electricity consumption?
2. How does consumption evolve over time, and what recurring temporal patterns can be identified?
3. When do significant changes, unusual observations, or changes in variability occur?
4. Can recurring consumption behaviors be identified and classified into meaningful behavioral regimes?

The architecture separates independent analytical criteria from downstream feature assembly, classification, validation, and reporting.

## 2. Data

### Primary dataset

The current primary dataset is a cleaned monthly national electricity consumption series.

| Attribute | Description |
|---|---|
| Country | Tunisia |
| Variable | Electricity consumption |
| Unit | GWh |
| Frequency | Monthly |
| First observation | January 2005 |
| Last observation | March 2022 |
| Number of observations | 207 |
| Main source | data.gov.tn |
| Supplementary source | INS, Bulletin Mensuel de Statistiques, August 2022 |

The final three observations (January–March 2022) come from INS and are provisional.

The dataset contains source and quality metadata, including data flags, provenance flags, notes, source references, and original row references.

### Additional datasets

The architecture supports supplementary datasets when available:

- Monthly weather observations.
- Annual economic indicators.
- Hourly electricity peak-load observations.
- Monthly electricity production.
- COVID-19 stringency indicators.

These inputs are optional and are activated through `models/config.yaml` only when suitable data are available.

**Important:** Monthly energy consumption (GWh) and instantaneous electrical power demand (MW) are different quantities. Monthly consumption cannot establish actual hourly or intraday peak load.

## 3. Project architecture

The project follows a staged, CSV-first architecture.

```text
Behavior/
│
├── data/
│   ├── models_input/
│   │   ├── consommation_monthly_clean.csv
│   │   ├── weather_monthly.csv
│   │   ├── macro_annual.csv
│   │   ├── peak_hourly.csv
│   │   ├── production_monthly_cleaned.csv
│   │   └── covid_stringency.csv
│   │
│   └── models_output/
│       └── <run_id>/
│           ├── features/
│           ├── figures/
│           ├── metrics/
│           ├── classifications/
│           ├── reports/
│           └── run_manifest.json
│
└── models/
    ├── config.yaml
    ├── ingest_validate.py
    ├── feature_base.py
    ├── stl_core.py
    │
    └── criterion_modules/
        ├── descriptive_statistics.py
        ├── seasonality_analysis.py
        ├── trend_growth.py
        ├── volatility_analysis.py
        ├── temporal_dependence.py
        ├── climate_sensitivity.py
        ├── economic_sensitivity.py
        ├── peak_analysis.py
        └── change_point_detection.py
```

The tree is illustrative; optional scripts and future modules may be added as development progresses.

## 4. Pipeline stages

### Stage 01 — Data ingestion and validation

**Script:** `models/ingest_validate.py`

Responsibilities:

- Load and validate the primary monthly dataset.
- Check dates, duplicates, missing observations, units, and plausible values.
- Apply the configured data-quality policy.
- Preserve provenance and quality metadata.
- Create an immutable input snapshot.
- Generate validation metrics and update the run manifest.

Main output:

`features/validated_monthly.csv`

### Stage 02 — Shared feature engineering

**Script:** `models/feature_base.py`

Creates common features used by the analytical modules, including:

- Calendar and time-index features.
- Days per month and consumption per day.
- Ramadan and Eid calendar indicators.
- Public holiday and working-day features.
- Lagged consumption features.
- Rolling consumption features.
- COVID-period indicators.
- Additional validated external features when available.

The stage is designed to be deterministic and to avoid using future observations when constructing time-safe features.

Main output:

`features/feature_base.csv`

### Stages 03–11 — Independent analytical criteria

Each criterion module performs a distinct analytical task using the shared Stage 02 dataset and any additional inputs it requires.

The criterion modules are designed to be independent of one another. They can run separately or in parallel because they do not need to consume each other's outputs.

| Module | Analytical criterion | Main purpose |
|---|---|---|
| 03 | Descriptive statistics | Characterize consumption levels and dispersion |
| 04 | Seasonality analysis | Identify recurring annual seasonal patterns |
| 05 | Trend and growth | Estimate long-term trends, growth rates, and acceleration |
| 06 | Volatility analysis | Measure variability and changes in residual volatility |
| 07 | Temporal dependence | Investigate autocorrelation and temporal persistence |
| 08 | Climate sensitivity | Examine relationships between weather and consumption |
| 09 | Economic sensitivity | Examine relationships with economic indicators |
| 10 | Peak analysis | Characterize high-consumption periods and, with suitable data, actual load peaks |
| 11 | Change-point detection | Identify candidate changes in consumption level and trend |

Modules 08 and 09 require additional weather and economic datasets. Module 10 requires suitable peak data for actual electrical-load analysis.

Modules should report insufficient data rather than manufacture missing information.

### Anomaly detection inputs

The project also has anomaly-detection results produced by M2.

These include:

- A detailed anomaly-detection dataset.
- A combined consumption–production anomaly dataset.

They contain detector scores, detection status, contributing methods, evidence coverage, disagreement indicators, and preliminary assessments.

These results are preserved as external analytical inputs for downstream investigation.

They are not automatically treated as evidence of invalid source data, and their preliminary labels are not final behavioral classifications.

A separate Module 12 is not assumed to be necessary if the existing M2 outputs already provide the required detection information. This remains an architectural decision to keep consistent across the implementation and configuration.

### Module 13 onward — Feature assembly and behavioral analysis

The intended downstream architecture is:

| Module | Responsibility |
|---|---|
| 13 | Assemble and align analytical features |
| 14 | Identify and classify behavioral regimes |
| 15 | Validate classification stability and quality |
| 16 | Produce consolidated results and reports |

These stages consume the outputs of the independent analytical criteria.

Feature assembly is the integration point: it brings together the criterion results without making the criterion modules dependent on each other.

Classification and validation are performed only after the required features have been assembled.

## 5. Analytical design principles

The project follows several methodological principles.

### Independence of analytical criteria

Criterion modules must not depend on the successful execution of other criterion modules.

They share upstream validated data but generate their own results independently.

### Data integrity

Original consumption observations are preserved. Data-quality flags and anomaly-detection flags have different meanings and must not be conflated.

Missing or invalid observations are handled according to the configured quality policy.

### Reproducibility

Every execution should have a unique run identifier and retain:

- Input snapshots.
- Configuration.
- Generated features.
- Diagnostic figures.
- Metrics.
- Execution status.
- Warnings and errors.

### Temporal integrity

Time-dependent features must respect chronological ordering.

Retrospective descriptive analyses must not be presented as leakage-safe forecasting features.

### Statistical caution

Detected changes and anomalies are candidates for investigation, not automatic evidence of causality.

Associations with climate, economic conditions, or production must be interpreted in the context of data availability and methodological limitations.

## 6. Configuration

The central configuration file is:

`models/config.yaml`

It controls:

- Dataset paths and column mappings.
- Dataset metadata.
- Data-quality policies.
- COVID-period definitions.
- Shared feature settings.
- Optional external datasets.
- Pipeline stage activation.
- Output directories.
- Run identifiers and version information.

Module-specific analytical parameters may also be defined within individual criterion scripts.

Configuration should be reviewed whenever a new dataset, module, or analytical method is introduced.

## 7. Running the pipeline

Run commands from the project root (`Behavior/`) with the project's Python environment activated.

### Stage 01 — Validate the input data

```bash
python models/ingest_validate.py --config models/config.yaml --run-id my_run
```

### Stage 02 — Generate shared features

```bash
python models/feature_base.py --config models/config.yaml --run-id my_run
```

### Run an analytical criterion

For example:

```bash
python models/criterion_modules/trend_growth.py --run-id my_run
```

```bash
python models/criterion_modules/volatility_analysis.py --run-id my_run
```

```bash
python models/criterion_modules/temporal_dependence.py --run-id my_run
```

```bash
python models/criterion_modules/change_point_detection.py --run-id my_run
```

Replace `my_run` with the identifier used in Stages 01 and 02.

Each criterion module should be run only after the shared input features have been successfully generated.

## 8. Outputs and traceability

Each analytical module produces its own outputs inside the corresponding run directory.

The general output structure is:

```text
models_output/<run_id>/
│
├── features/
│   ├── validated_monthly.csv
│   ├── feature_base.csv
│   └── <module_name>.csv
│
├── figures/
│   └── <module_name>_*.png
│
├── metrics/
│   └── <module_name>.json
│
├── classifications/
│
├── reports/
│
└── run_manifest.json
```

The manifest records the execution status and outputs of the pipeline stages.

Previous runs should be retained rather than overwritten when testing methodological or configuration changes.

## 9. Current development status

The project is being developed incrementally.

| Component | Status |
|---|---|
| Stage 01 — Ingestion and validation | Implemented |
| Stage 02 — Shared feature engineering | Implemented |
| Module 03 — Descriptive statistics | Implemented |
| Module 04 — Seasonality analysis | Implemented |
| Module 05 — Trend and growth | Implemented |
| Module 06 — Volatility | Implemented |
| Module 07 — Temporal dependence | Implemented |
| Module 08 — Climate sensitivity | Requires additional data |
| Module 09 — Economic sensitivity | Requires additional data |
| Module 10 — Peak analysis | Additional peak data required for actual load analysis |
| Module 11 — Change-point detection | Implemented |
| Module 12 — Separate anomaly module | Under architectural review; existing M2 results may make it unnecessary |
| Module 13 — Feature assembly | Planned |
| Module 14 — Behavioral classification | Planned |
| Module 15 — Classification validation | Planned |
| Module 16 — Reporting | Planned |

Implementation status does not necessarily mean that every module has completed validation on the final production dataset.

## 10. Limitations

- The primary dataset is monthly and cannot resolve daily or intraday consumption behavior.
- The 2022 observations are provisional.
- Some source cleaning and imputation procedures are not fully documented.
- External weather and economic variables are not yet enabled.
- Some statistical diagnostics may be restricted to sufficiently long contiguous observation segments.
- Change-point detection is retrospective and does not establish causality.
- Behavioral classes must be validated for stability and interpretability before being treated as meaningful categories.

## 11. Development roadmap

1. Complete validation of the existing criterion modules.
2. Obtain and integrate the additional datasets required by Modules 08–10.
3. Finalize the interface between M2 anomaly outputs and the downstream diagnostic modules.
4. Implement Module 13 feature assembly.
5. Develop and compare behavioral classification approaches in Module 14.
6. Validate classification quality and temporal stability in Module 15.
7. Consolidate results, visualizations, and documentation in Module 16.

---

**Project:** Tunisia Electricity Behavior Analysis Pipeline (TEIP)

**Primary objective:** Extract, investigate, and classify electricity consumption behavior using a reproducible, modular statistical analysis framework.