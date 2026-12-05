"""
Event analysis package.

Purpose: structure verified events (configs/taxonomy.yaml) for event-study
analysis: separate consumption/production impact hypotheses, pre/post
windows (configs/analysis.yaml event_study), and relationship
interpretation status assignment (HYPOTHESIS_ONLY through CAUSAL_EVIDENCE).
An M2 anomaly never proves an external event; an event never proves a
cause — both must be stated explicitly in any output this module produces.

Status: NOT IMPLEMENTED.
"""


def build_event_study(*args, **kwargs):
    raise NotImplementedError("build_event_study() is not implemented.")
