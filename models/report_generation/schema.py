"""Public report options and the renderer's data model."""
from dataclasses import dataclass, field
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat, StringConstraints

Indicator = Annotated[str, StringConstraints(pattern=r"^[a-z][a-z0-9_]{0,63}$")]
Country = Annotated[str, StringConstraints(pattern=r"^[A-Z]{3}$")]


class ReportOptions(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)] | None = None


class HistoricalOptions(ReportOptions):
    kind: Literal["history"]
    start_year: int = Field(ge=1900, le=2100)
    end_year: int = Field(ge=1900, le=2100)
    indicators: list[Indicator] = Field(min_length=1, max_length=8)


class ForecastOptions(ReportOptions):
    kind: Literal["forecast"]
    months: int = Field(ge=1, le=60)
    changes: dict[Indicator, FiniteFloat] = Field(default_factory=dict, max_length=5)


class ComparisonOptions(ReportOptions):
    kind: Literal["comparison"]
    start_year: int = Field(ge=1900, le=2100)
    end_year: int = Field(ge=1900, le=2100)
    indicator: Indicator
    countries: list[Country] = Field(min_length=1, max_length=5)


ReportRequest = Annotated[
    HistoricalOptions | ForecastOptions | ComparisonOptions,
    Field(discriminator="kind"),
]


@dataclass
class Series:
    label: str
    values: list[float | None]
    dashed: bool = False


@dataclass
class Chart:
    labels: list[str]
    unit: str
    series: list[Series]
    band: tuple[list[float | None], list[float | None]] | None = None
    bars: bool = False


@dataclass
class Section:
    title: str
    text: str = ""
    chart: Chart | None = None
    columns: tuple[str, ...] = ()
    rows: list[tuple] = field(default_factory=list)


@dataclass
class Report:
    title: str
    category: str
    period: str
    highlights: list[tuple[str, str]]
    sections: list[Section]
    sources: list[str]
    notes: list[str] = field(default_factory=list)
    model_runs: dict[str, str] = field(default_factory=dict)
