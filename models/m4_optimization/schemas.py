"""Request schemas of the M4 REST API (no accounts: TEIP has no authentication)."""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from .scenarios.schema import ObjectiveConfig, ObjectiveName, ScenarioConfig


class ScenarioCreate(BaseModel):
    config: ScenarioConfig


class OptimizationRequest(BaseModel):
    scenario_id: str | None = None
    scenario: ScenarioConfig | None = None
    objective: ObjectiveConfig | None = Field(None, description="Overrides the scenario objective")


class SimulationRequest(BaseModel):
    scenario_id: str | None = None
    scenario: ScenarioConfig | None = None
    capacity_plan: dict[str, dict[int, float]] | None = Field(
        None, description="Optional additions {technology: {year: MW}}; empty = existing fleet only")


class ParetoRequest(BaseModel):
    scenario_id: str | None = None
    scenario: ScenarioConfig | None = None
    primary: ObjectiveName = "min_cost"
    secondary: ObjectiveName = "min_emissions"
    points: int = Field(6, ge=3, le=15)


class CompareRequest(BaseModel):
    run_ids: list[str] = Field(..., min_length=1, max_length=10)


class AgentStartRequest(BaseModel):
    message: str = Field(..., min_length=3, max_length=4000)
    title: str | None = Field(None, max_length=200)


class AgentMessageRequest(BaseModel):
    message: str | None = Field(None, max_length=4000)
    answers: dict[str, Any] | None = Field(None, description="Structured answers {question_id: value | 'accept'}")


class ApprovalRequest(BaseModel):
    approve: bool
    comment: str = Field("", max_length=2000)


class SelectionRequest(BaseModel):
    strategy_id: str
    comment: str = Field("", max_length=2000)


class DecisionRequest(BaseModel):
    comment: str = Field("", max_length=4000)


class RejectRequest(BaseModel):
    reason: str = Field(..., min_length=5, max_length=4000)


class RevisionRequest(BaseModel):
    comment: str = Field(..., min_length=5, max_length=4000)
