"""Regularized monthly response model; COVID as a historical adjustment, never an editable lever."""
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from .config import FEATURES

def fit(X,y,alpha=80.0):
    model=make_pipeline(StandardScaler(),Ridge(alpha=alpha))
    model.fit(X[FEATURES],y)
    return model
