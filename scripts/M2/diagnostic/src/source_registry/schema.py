"""
Source registry schema definition.

Purpose: define the required fields and allowed values for every entry in
configs/sources.yaml, so the registry loader can validate entries before
anything else in the pipeline depends on them.

Status: IMPLEMENTED.
"""
from __future__ import annotations

from dataclasses import dataclass

REQUIRED_FIELDS = [
    "source_id",
    "name",
    "category",
    "access_type",
    "endpoint_or_url",
    "auth",
    "env_var_name",
    "expected_variables",
    "native_frequency",
    "units",
    "geographic_coverage",
    "expected_start",
    "license_or_terms_note",
    "robots_txt_status",
    "reliability_tier",
    "status",
    "notes",
]

VALID_ACCESS_TYPES = {"API", "FILE_DOWNLOAD", "SCRAPER", "MANUAL"}
VALID_AUTH = {"none", "free_key", "account"}
VALID_RELIABILITY_TIERS = {1, 2, 3, 4, 5}
VALID_STATUSES = {"PLANNED", "IMPLEMENTED", "DEPRECATED", "BLOCKED"}
VALID_ROBOTS_STATUS = {"TO_CHECK", "ALLOWED", "DISALLOWED", "PARTIAL", "NOT_APPLICABLE"}


@dataclass
class SourceEntry:
    source_id: str
    name: str
    category: str
    access_type: str
    endpoint_or_url: str
    auth: str
    env_var_name: str
    expected_variables: str
    native_frequency: str
    units: str
    geographic_coverage: str
    expected_start: str
    license_or_terms_note: str
    robots_txt_status: str
    reliability_tier: int
    status: str
    notes: str

    def validate(self) -> list[str]:
        """Return a list of validation error strings (empty if valid)."""
        errors = []
        if self.access_type not in VALID_ACCESS_TYPES:
            errors.append(
                f"{self.source_id}: invalid access_type '{self.access_type}'"
            )
        if self.auth not in VALID_AUTH:
            errors.append(f"{self.source_id}: invalid auth '{self.auth}'")
        if self.reliability_tier not in VALID_RELIABILITY_TIERS:
            errors.append(
                f"{self.source_id}: invalid reliability_tier '{self.reliability_tier}'"
            )
        if self.status not in VALID_STATUSES:
            errors.append(f"{self.source_id}: invalid status '{self.status}'")
        if self.robots_txt_status not in VALID_ROBOTS_STATUS:
            errors.append(
                f"{self.source_id}: invalid robots_txt_status "
                f"'{self.robots_txt_status}'"
            )
        if self.auth != "none" and not self.env_var_name:
            errors.append(
                f"{self.source_id}: auth='{self.auth}' requires env_var_name"
            )
        return errors
