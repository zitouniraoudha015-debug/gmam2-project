"""Response models. They define the API contract and the generated /docs page."""
from typing import Literal
from pydantic import BaseModel, Field


class Kpi(BaseModel):
    id: str
    name: str
    unit: str
    decimals: int
    better: Literal["up", "down"] = Field(description="Direction that counts as an improvement")
    chart: str = Field(description="Chart type the front end uses for this KPI")
    formula: str
    question: str
    reading: str
    why: str
    first_year: int
    last_year: int
    first: float
    latest: float
    five_years_ago: float
    change_total: float
    change_5y: float
    change_unit: Literal["pts", "%"]
    values: list[float] = Field(description="One value per year, aligned with `years`")


class KpiList(BaseModel):
    years: list[int]
    kpis: list[Kpi]


class Peer(BaseModel):
    name: str
    year: int
    value: float = Field(description="g CO2 per kWh, latest available year")


class Extras(BaseModel):
    intensity_path: dict[str, list[float]]
    renewable_sources: dict[str, list[float]]
    peers: list[Peer]


class PanelRow(BaseModel):
    year: int
    demand_gwh: float
    generation_gwh: float
    gen_gas_gwh: float
    renewables_gwh: float
    gen_wind_gwh: float
    gen_solar_gwh: float
    gen_hydro_gwh: float
    gen_bio_other_gwh: float
    cap_gas_mw: float
    co2_intensity_g_kwh: float
    population_m: float
    gdp_bn_usd_2015: float
    steg_peak_mw: float


class Health(BaseModel):
    status: Literal["ok"]
    years: str
    kpis: int
