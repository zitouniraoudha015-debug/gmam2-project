"""
Feature engineering package.

Purpose: derive analysis features (e.g. degree-days aggregation, lagged
external factors, event-window indicators) from aligned processed data.
All derived features must be tagged DataType.DERIVED and must document
their construction method.

Status: NOT IMPLEMENTED.
"""


def build_features(*args, **kwargs):
    raise NotImplementedError("build_features() is not implemented.")
