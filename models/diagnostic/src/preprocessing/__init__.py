"""
Preprocessing package.

Purpose: clean raw/interim data (type coercion, unit normalization, naming
normalization) into data/processed/, preserving native frequency per source
(see configs/analysis.yaml mixed_frequency_policy). No silent interpolation
or outlier deletion — any imputation must be explicit, configurable, and
stored separately from original observations.

Status: NOT IMPLEMENTED.
"""


def preprocess_dataset(*args, **kwargs):
    raise NotImplementedError("preprocess_dataset() is not implemented.")
