"""Conservative interaction report: no unsupported fitted cross-terms."""
import pandas as pd

def analyze(run_id,version):
    return pd.DataFrame([dict(factor_a='cooling',factor_b='heating',interaction_gwh=None,status='NOT_ESTIMATED_IN_ADDITIVE_V4',reason='Prevent unstable pairwise effects in short monthly data',run_id=run_id,dataset_version=version)])
