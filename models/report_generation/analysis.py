"""Read model coverage and compute the requested subset with the local pipelines."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .schema import Chart, ComparisonOptions, ForecastOptions, HistoricalOptions, Report, Section, Series

ROOT = Path(__file__).resolve().parents[2]
M3_ENERGY = ROOT / "data/models_input/m3/countries_energy.csv"
M3_COUNTRIES = M3_ENERGY.with_name("countries_reference.csv")

BENCHMARK_LABELS = {
    "electricity_demand_twh": "Electricity demand",
    "electricity_demand_per_capita": "Electricity demand per person",
    "renewables_share_electricity": "Renewable share of generation",
    "gas_share_electricity": "Gas share of generation",
    "net_electricity_imports_share_demand": "Net imports as a share of demand",
    "power_co2_intensity": "Carbon intensity of power",
    "gdp_per_capita_constant_usd": "Real GDP per person",
}

UNIT_LABELS = {
    "percent_of_generation": "% of generation",
    "percent_of_demand": "% of demand",
    "gCO2_per_kWh": "g CO2 / kWh",
    "kWh_per_person": "kWh / person",
    "constant_USD": "constant USD",
}


def relative(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return path.name


def year_label(start: int, end: int) -> str:
    return str(start) if start == end else f"{start}–{end}"


def selected_years(start: int, end: int) -> list[int]:
    if start > end:
        raise ValueError("The end year must be on or after the start year.")
    return list(range(start, end + 1))


def unique(items: list[str], field: str) -> list[str]:
    if len(set(items)) != len(items):
        raise ValueError(f"Choose each {field} only once.")
    return items


def historical_data() -> tuple[pd.DataFrame, list[dict]]:
    from models.main_dashboard import build_panel, compute_kpis

    panel = build_panel.build()
    metrics = compute_kpis.compute(panel)
    metrics["demand"] = panel["demand_gwh"] / 1000
    metrics["generation"] = panel["generation_gwh"] / 1000
    meta = [
        {"id": "demand", "name": "Electricity demand", "unit": "TWh", "formula": "Annual electricity demand"},
        {"id": "generation", "name": "Domestic generation", "unit": "TWh", "formula": "Annual domestic generation"},
        *[{key: item[key] for key in ("id", "name", "unit", "formula")} for item in compute_kpis.KPI_META],
    ]
    return metrics.sort_index(), meta


def historical_catalog() -> dict:
    data, meta = historical_data()
    return {"indicators": [
        {**item, "years": data.index[np.isfinite(data[item["id"]])].astype(int).tolist()}
        for item in meta if np.isfinite(data[item["id"]]).any()
    ]}


def historical_report(options: HistoricalOptions) -> Report:
    from models.main_dashboard import build_panel

    data, meta = historical_data()
    by_id = {item["id"]: item for item in meta}
    years = selected_years(options.start_year, options.end_year)
    sections, highlights = [], []
    for indicator in unique(options.indicators, "indicator"):
        if indicator not in by_id:
            raise ValueError(f"Unknown historical indicator: {indicator}.")
        meta_item = by_id[indicator]
        values = data[indicator].reindex(years).astype(float)
        missing = values.index[~np.isfinite(values)].tolist()
        if missing:
            raise ValueError(f"{meta_item['name']} is unavailable for {', '.join(map(str, missing))}.")
        labels = list(map(str, years))
        unit = meta_item["unit"]
        first, last = float(values.iloc[0]), float(values.iloc[-1])
        summary = f"{last:,.2f} {unit} in {years[-1]}."
        if len(years) > 1:
            change_unit = "percentage points" if unit == "%" else unit
            summary = f"{first:,.2f} {unit} in {years[0]} and {summary} Change: {last - first:+,.2f} {change_unit}."
        sections.append(Section(
            meta_item["name"], f"{summary} Definition: {meta_item['formula']}.",
            Chart(labels, unit, [Series(meta_item["name"], values.tolist())], bars=indicator == "import_dependence"),
            ("Year", f"Value ({unit})"), list(zip(labels, values.tolist())),
        ))
        highlights.append((f"{meta_item['name']} · {years[-1]}", f"{last:,.2f} {unit}"))
    return Report(
        options.title or "Tunisia energy analysis", "Historical analysis", year_label(years[0], years[-1]),
        highlights[:3], sections,
        [relative(p) for p in [build_panel.RAW / "energy_tunisia.csv", build_panel.RAW / "electricity_mix.csv",
                               build_panel.RAW / "macro_tunisia.csv", build_panel.EXT / "steg_peak_demand.csv"]],
        ["Annual indicators are calculated with the main dashboard’s local panel and KPI functions."],
    )


def m3_data() -> tuple[pd.DataFrame, dict[str, str]]:
    keys = ["country", "indicator", "year"]
    data = pd.read_csv(M3_ENERGY, usecols=[*keys, "value", "unit", "quality_flag"])
    data["value"] = pd.to_numeric(data["value"], errors="coerce")
    data = data[data["quality_flag"].isin(["observed", "provisional"]) & np.isfinite(data["value"])]
    data = data[data["unit"].notna() & data["unit"].str.strip().ne("")]
    if data.duplicated(keys).any():
        raise ValueError("M3 contains duplicate country, year and indicator rows.")
    names = pd.read_csv(M3_COUNTRIES, usecols=["country", "country_name"]).set_index("country")["country_name"].to_dict()
    return data[data["country"].isin(names)], names


def comparison_catalog() -> dict:
    data, names = m3_data()
    indicators = []
    for key, group in data.groupby("indicator"):
        if "TUN" not in group["country"].values or group["unit"].nunique() != 1:
            continue
        coverage = {code: sorted(rows["year"].astype(int).tolist()) for code, rows in group.groupby("country")}
        if len(coverage) < 2:
            continue
        unit = group["unit"].iloc[0]
        indicators.append({"id": key, "name": BENCHMARK_LABELS.get(key, key.replace("_", " ").capitalize()),
                           "unit": UNIT_LABELS.get(unit, unit.replace("_", " ")), "coverage": coverage})
    indicators.sort(key=lambda item: (item["id"] not in BENCHMARK_LABELS, item["name"]))
    if not indicators:
        raise ValueError("No compatible M3 country indicators are available.")
    return {"countries": [{"code": code, "name": name} for code, name in names.items() if code != "TUN"],
            "indicators": indicators}


def comparison_report(options: ComparisonOptions) -> Report:
    data, names = m3_data()
    years = selected_years(options.start_year, options.end_year)
    countries = ["TUN", *unique(options.countries, "country")]
    if "TUN" in options.countries or any(code not in names for code in countries):
        raise ValueError("Choose valid comparison countries. Tunisia is included automatically.")
    matched = data[(data["indicator"] == options.indicator) & data["country"].isin(countries)]
    if matched.empty or matched["unit"].nunique() != 1:
        raise ValueError("This indicator is unavailable or has inconsistent country units.")
    current = matched[matched["year"].isin(years)]
    pivot = current.pivot(index="year", columns="country", values="value").reindex(index=years, columns=countries)
    for code in countries:
        missing = pivot.index[pivot[code].isna()].tolist()
        if missing:
            raise ValueError(f"{names[code]} has no observations for {', '.join(map(str, missing))}. Select a shared period.")
    key = options.indicator
    label = BENCHMARK_LABELS.get(key, key.replace("_", " ").capitalize())
    raw_unit = matched["unit"].iloc[0]
    unit = UNIT_LABELS.get(raw_unit, raw_unit.replace("_", " "))
    means = pivot.mean()
    provisional = int(current["quality_flag"].eq("provisional").sum())
    first, last = years[0], years[-1]
    section = Section(
        label, f"Yearly observations in {unit}. Period means give each selected year equal weight.",
        Chart(list(map(str, years)), unit, [Series(names[code], pivot[code].tolist()) for code in countries]),
        ("Country", str(first), str(last), "Period mean") if first != last else ("Country", str(last)),
        [(names[code], pivot.loc[first, code], pivot.loc[last, code], means[code]) if first != last
         else (names[code], pivot.loc[last, code]) for code in countries],
    )
    year_table = Section("Annual data", columns=("Year", *(names[code] for code in countries)),
                         rows=[(year, *pivot.loc[year].tolist()) for year in years])
    notes = [
        "Selected-window comparison calculated from the annual M3 inputs. Coverage must be complete for each selected country.",
        f"{provisional} of {len(current)} source observations are flagged provisional.",
    ]
    return Report(
        options.title or "Tunisia and peer countries", "Country comparison", year_label(first, last),
        [(f"{names[code]} · period mean", f"{means[code]:,.5g} {unit}") for code in countries[:3]],
        [section, year_table], [relative(M3_ENERGY), relative(M3_COUNTRIES)], notes,
    )


def forecast_catalog() -> dict:
    from models.m1_forecast import pipeline

    history = pipeline.history()
    result = {"last_observed": history["last_observed_month"], "max_months": pipeline.MAX_FORECAST_MONTHS,
              "factors": [], "what_if_error": None}
    try:
        result["factors"] = pipeline.factors()["factors"]
    except (ImportError, OSError, ValueError, KeyError) as exc:
        result["what_if_error"] = str(exc)
    return result


def forecast_report(options: ForecastOptions) -> Report:
    from models.m1_forecast import pipeline

    with pipeline._LOCK:
        last = pd.Period(pipeline.history()["last_observed_month"], freq="M")
        target = last + options.months
        if options.months > pipeline.MAX_FORECAST_MONTHS:
            raise ValueError(f"M1 supports up to {pipeline.MAX_FORECAST_MONTHS} forecast months.")

        factors = {}
        if options.changes:
            factors = {item["factor"]: item for item in pipeline.factors()["factors"]}
            for key, value in options.changes.items():
                factor = factors.get(key)
                if factor is None or not factor["observed_min"] <= value <= factor["observed_max"]:
                    raise ValueError(f"{key} must be an editable M1 weather factor within its observed range.")
                if factor["integer"] and (value % 1 or value > target.days_in_month):
                    raise ValueError(f"{factor['label']} must be an integer no greater than {target.days_in_month}.")

        run = pipeline.run_forecast(target.year, target.month, publish=False)
        scenario = None
        if options.changes:
            from models.m1_forecast.whatif_engine.data_loader import load_data
            from models.m1_forecast.whatif_engine.scenario_simulator import simulate

            frame, version, _ = load_data(pipeline.INPUT)
            bundle = pipeline._v4_model_bundle(frame, version)
            scenario, contributions = simulate(bundle, frame, target.year, target.month, options.changes)

    future = [p for p in run["points"] if p["is_forecast"]]
    baseline = float(run["target_forecast_gwh"])
    if not future or len(future) != options.months or future[-1]["month"] != str(target):
        raise ValueError("M1 did not return all requested forecast months.")
    previous = [p for p in run["points"] if not p["is_forecast"]][-12:]
    points = previous + future
    labels = [p["month"] for p in points]
    chart = Chart(labels, "GWh", [
        Series("Observed demand", [p["demand_gwh"] for p in points]),
        Series("M1 baseline", [*[None] * (len(previous) - 1), previous[-1]["demand_gwh"],
                              *[p["forecast_gwh"] for p in future]], dashed=True),
    ], ([p["lower_95"] for p in points], [p["upper_95"] for p in points]))
    tables = [
        Section("Monthly forecast", "The chart shows up to the preceding 12 observed months.",
                chart, ("Month", "Forecast (GWh)", "95% lower", "95% upper"),
                [(p["month"], p["forecast_gwh"], p["lower_95"], p["upper_95"]) for p in future]),
    ]
    highlights = [("Target-month forecast", f"{baseline:,.2f} GWh"),
                  ("Forecast horizon", f"{options.months} months")]
    notes = [
        run.get("interval_note") or "Prediction intervals are model-based.",
        run.get("forecast_assumptions") or "See the M1 model documentation for assumptions.",
    ]
    if scenario is not None:
        adjusted = baseline + scenario["delta_gwh"]
        if not np.isfinite(adjusted) or adjusted < 0:
            raise ValueError("The selected weather scenario gives an invalid demand forecast.")
        highlights.append(("What-If demand", f"{adjusted:,.2f} GWh"))
        chart.series.append(Series("What-If target", [None] * (len(labels) - 1) + [adjusted]))
        impacts = {item.factor: item.delta_gwh for item in contributions.itertuples(index=False)}
        rows = []
        for key, edits in scenario["applied_changes"].items():
            meta = factors[key]
            rows.append((meta["label"], meta["unit"], edits["baseline"], edits["scenario"], impacts.get(key)))
        tables.append(Section(
            f"Weather What-If · {target}",
            f"The edited weather adds {scenario['delta_gwh']:+,.2f} GWh to the M1 target-month forecast. "
            f"The resulting demand is {adjusted:,.2f} GWh.",
            columns=("Factor", "Unit", "Baseline", "Edited", "Impact (GWh)"), rows=rows,
        ))
        notes.extend([
            "The local M1 weather model estimates the target-month change. The other forecast months retain the baseline.",
            "Factor impacts use the weather engine’s Shapley contributions for the selected joint scenario. They describe model associations.",
            *scenario["warnings"],
        ])
    return Report(
        options.title or "Tunisia electricity demand forecast", "Forecast and weather scenarios",
        f"{future[0]['month']} to {future[-1]['month']}", highlights, tables, [relative(pipeline.INPUT)],
        list(dict.fromkeys(notes)), {"m1": run["run_id"], "m1_version": run["model_version"]},
    )
