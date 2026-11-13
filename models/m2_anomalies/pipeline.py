"""2-of-3 detectors + reconciled energy balance; consumes M1 OOS residuals.

Replace this interface with the corresponding team-validated Python pipeline.
"""
from pathlib import Path

def run(input_dir:Path, output_dir:Path, run_id:str)->dict:
    raise NotImplementedError('Real m2_anomalies pipeline is not integrated yet. See docs/COMPLETE_ARCHITECTURE.md')
