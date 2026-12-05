"""
Pydantic schema for LLM-extracted structured events.

Purpose: a strict, validated schema matching the Master Implementation
Prompt's required event JSON structure (Part VI, section 15), constrained
to the controlled vocabularies in configs/taxonomy.yaml. Any LLM output
that does not validate against this schema is rejected rather than
silently coerced.

Status: IMPLEMENTED.
"""
from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator

EventCategory = Literal[
    "CLIMATE",
    "ECONOMIC",
    "POLITICAL",
    "GEOPOLITICAL",
    "ENERGY_MARKET",
    "REGULATORY",
    "INFRASTRUCTURE",
    "INDUSTRIAL",
    "SOCIAL",
    "INTERNATIONAL_AGREEMENT",
    "OTHER",
]

TunisiaRelevance = Literal[
    "DIRECT_TUNISIA_IMPACT",
    "REGIONAL_IMPACT",
    "GLOBAL_INDIRECT_IMPACT",
    "CONTEXTUAL_ONLY",
    "UNKNOWN",
]

ExpectedDirection = Literal["positive", "negative", "mixed", "unknown"]

VerificationStatus = Literal[
    "UNVERIFIED",
    "PARTIALLY_VERIFIED",
    "VERIFIED",
    "CONFLICTING_EVIDENCE",
    "REJECTED",
]

SupportedLanguage = Literal["en", "fr", "ar"]


class ExtractedEvent(BaseModel):
    """Structured event extracted from a single article by an LLM.

    Mirrors the JSON structure specified in the Master Implementation
    Prompt (Part VI #15), constrained to configs/taxonomy.yaml vocabularies
    where applicable. `verification_status` must always start as
    "unverified" or "UNVERIFIED" at extraction time — LLM output alone can
    never set this to VERIFIED (see docs/limitations.md and
    configs/taxonomy.yaml verification_statuses comment).
    """

    event_id: str
    title: str
    description: str
    original_language: SupportedLanguage
    event_date: date | None = Field(
        default=None,
        description="Null if the source text does not explicitly state a date.",
    )
    publication_date: date | None = None
    collection_date: date
    geography: list[str] = Field(default_factory=list)
    countries: list[str] = Field(default_factory=list)
    entities: list[str] = Field(default_factory=list)
    event_category: EventCategory
    event_subcategory: str | None = None
    energy_commodities: list[str] = Field(default_factory=list)
    energy_infrastructure: list[str] = Field(default_factory=list)
    affected_sectors: list[str] = Field(default_factory=list)
    potential_mechanisms: list[str] = Field(default_factory=list)
    expected_direction: ExpectedDirection = "unknown"
    potential_energy_impact: list[str] = Field(default_factory=list)
    tunisia_relevance: TunisiaRelevance = "UNKNOWN"
    severity: float = Field(ge=0.0, le=1.0)
    evidence_confidence: float = Field(ge=0.0, le=1.0)
    estimated_persistence: str = "unknown"
    source_references: list[str] = Field(default_factory=list)
    evidence_passages: list[str] = Field(default_factory=list)
    verification_status: VerificationStatus = "UNVERIFIED"
    uncertainties: list[str] = Field(default_factory=list)

    @field_validator("verification_status")
    @classmethod
    def _llm_cannot_self_verify(cls, v: str) -> str:
        if v in ("VERIFIED",):
            raise ValueError(
                "An LLM extraction may never set verification_status to "
                "VERIFIED directly; that status requires independent "
                "corroboration performed outside this module "
                "(see news_intelligence/verification)."
            )
        return v
