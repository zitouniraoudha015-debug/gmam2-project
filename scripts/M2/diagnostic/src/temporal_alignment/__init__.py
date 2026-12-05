"""
Temporal alignment package.

Purpose: align datasets of differing native frequency (daily climate,
monthly electricity, annual GDP) onto a common analysis timeline WITHOUT
fabricating sub-annual granularity for annual data. Any mixed-frequency
merge must be explicitly justified and documented (see
configs/analysis.yaml mixed_frequency_policy.require_justification_note).

Status: NOT IMPLEMENTED.
"""


def align_to_monthly(*args, **kwargs):
    raise NotImplementedError("align_to_monthly() is not implemented.")
