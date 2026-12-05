"""
Taxonomy classifier.

Purpose: assign an event_category, tunisia_relevance label, and lifecycle
stage from configs/taxonomy.yaml to an extracted event record. Must reject
(raise/flag) any category not present in the controlled vocabulary rather
than inventing a new one.

Status: NOT IMPLEMENTED.
"""


def classify_event(event_record: dict) -> dict:
    raise NotImplementedError("classify_event() is not implemented.")
