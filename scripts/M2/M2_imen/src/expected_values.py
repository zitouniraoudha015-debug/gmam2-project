"""Valeur attendue CAUSALE pour une serie mensuelle (Model 2).

Pour le mois t, on n'utilise QUE les mois strictement anterieurs a t.

  niveau(t)   = mediane des 12 mois precedant t                     (niveau recent)
  indice_k(t) = x[t-12k] / mediane des 12 mois precedant (t-12k)    (k = 1, 2, 3)
                -> "ce mois-la valait combien de fois le niveau de son epoque ?"
  attendu(t)  = niveau(t) x mediane(indice_1, indice_2, indice_3)

Ainsi la saisonnalite est portee par les indices (un mois d'aout est compare a des
mois d'aout) et la tendance par le niveau recent. Les medianes limitent l'influence
d'une valeur isolee aberrante. Il faut au moins 12 + 12*min_years mois d'historique.
"""
import numpy as np
import pandas as pd


def causal_expected(x: pd.Series, n_years: int = 3, min_years: int = 2) -> pd.DataFrame:
    v = x.to_numpy(dtype=float)
    n = len(v)
    level = np.full(n, np.nan); expected = np.full(n, np.nan); n_ref = np.zeros(n, dtype=int)
    for i in range(12, n):
        level[i] = np.median(v[i - 12:i])
        idx = [v[j] / np.median(v[j - 12:j])
               for j in (i - 12 * k for k in range(1, n_years + 1)) if j >= 12]
        n_ref[i] = len(idx)
        if len(idx) >= min_years:
            expected[i] = level[i] * np.median(idx)
    return pd.DataFrame({"expected": expected, "n_ref_years": n_ref}, index=x.index)


def seasonal_naive(x: pd.Series) -> pd.Series:
    """Baseline de comparaison : la valeur du meme mois l'an dernier."""
    return x.shift(12)