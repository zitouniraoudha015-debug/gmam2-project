"""
Validation package.

Purpose: validate ingested/processed datasets against documented schemas
(docs/data_dictionary.md), flagging missing values, out-of-range values,
and frequency/coverage gaps WITHOUT silently deleting or interpolating
anything (see configs/analysis.yaml imputation/outlier_handling policies).

Status: NOT IMPLEMENTED.
"""


def validate_dataset(*args, **kwargs):
    raise NotImplementedError("validate_dataset() is not implemented.")
