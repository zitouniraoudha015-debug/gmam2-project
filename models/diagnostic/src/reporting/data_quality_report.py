"""
Data quality report writer (skeleton).

Purpose: produce outputs/data_quality_report.json summarizing, per dataset
loaded via src/integration adapters: load status, row counts, null counts,
coverage range, and any notes/warnings raised by the adapter.

Status: NOT IMPLEMENTED. Only the expected shape is documented here so the
`audit` command can populate it in a future session.
"""
from __future__ import annotations


def build_data_quality_report(*args, **kwargs):
    raise NotImplementedError(
        "build_data_quality_report() is not implemented. The audit command "
        "currently writes a simpler inline summary; this function is a "
        "placeholder for a more complete data_quality_report.json."
    )
