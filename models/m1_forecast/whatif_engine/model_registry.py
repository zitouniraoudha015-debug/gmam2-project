"""Save/read trusted local models with identical feature contracts."""
import joblib
from pathlib import Path

def save(path,bundle):
    path.parent.mkdir(parents=True,exist_ok=True);joblib.dump(bundle,path)
def load(path):
    if not path.is_file(): raise FileNotFoundError(f'Model not trained yet: {path}; run train')
    return joblib.load(path) # load only artifacts created locally by this project
