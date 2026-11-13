"""Verifications de coherence et d'absence de fuite temporelle (E1).

Usage (depuis le dossier M2_imen/) :  python tests/test_data_and_methods.py     (ou pytest tests)
Le test principal (audit bout-en-bout) corrompt toutes les valeurs BRUTES posterieures a t,
relance nettoyage + residus, et verifie que rien de ce que le modele voit a l'instant t ne change.
"""
from pathlib import Path
import contextlib, io, os, sys, tempfile
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import data_validation as dv
import residuals as rs
import isolation_forest as ifo
from expected_values import causal_expected

RAW_ORIG = dv.RAW_CONSO
# Mois traites documentes dans docs/decisions.md (D1) : test de REGRESSION, les flags sont calcules par data_validation.py
EXPECTED_IMPUTED = ["2016-01", "2016-08", "2016-09", "2020-04"]
EXPECTED_SUSPECT = ["2012-02", "2012-03", "2016-02", "2018-11", "2018-12", "2020-05"]
_proc = pd.read_csv(ROOT / "data/processed/consommation_monthly_clean.csv", parse_dates=["date"], keep_default_na=False)
IMPUTED_D = list(_proc.loc[_proc["data_flag"] == "imputed_value", "date"])


def _pipeline(raw: pd.DataFrame):
    path = os.path.join(tempfile.mkdtemp(), "raw.xlsx")
    raw.to_excel(path, sheet_name="Dataset", index=False)
    dv.RAW_CONSO = path
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            clean = dv.clean_consumption()
    finally:
        dv.RAW_CONSO = RAW_ORIG
    c = clean.assign(date=pd.to_datetime(clean["date"])).set_index("date")
    return c["conso_gwh_clean"], rs.build(c["conso_gwh_clean"], c[rs.FLAG_COLS])


def test_imputed_list_matches_cleaning():
    raw = pd.read_excel(RAW_ORIG, sheet_name="Dataset"); raw.columns = ["date", "v", "src"]
    x, _ = _pipeline(raw.assign(date=pd.to_datetime(raw["date"])))
    changed = x.index[~np.isclose(x.values, raw["v"].values, atol=0.006)].strftime("%Y-%m").tolist()
    assert changed == EXPECTED_IMPUTED, f"mois documentes ({EXPECTED_IMPUTED}) different des mois modifies ({changed})"
    _, o = _pipeline(raw.assign(date=pd.to_datetime(raw["date"])))
    assert o.index[o.data_flag == "imputed_value"].strftime("%Y-%m").tolist() == EXPECTED_IMPUTED
    assert o.index[o.data_flag == "suspect_value"].strftime("%Y-%m").tolist() == EXPECTED_SUSPECT


def test_provenance_flags():
    """2021 : 12 valeurs a >2 decimales (provenance a verifier) ; production : 9 mois sans source."""
    c = pd.read_csv(ROOT / "data/processed/consommation_monthly_clean.csv", parse_dates=["date"], keep_default_na=False)
    assert (c.loc[c.provenance_flag == "non_raw_precision", "date"].dt.year == 2021).all()
    assert (c.provenance_flag == "non_raw_precision").sum() == 12
    p = pd.read_csv(ROOT / "data/processed/production_monthly_clean.csv", parse_dates=["date"], keep_default_na=False)
    assert p.loc[p.provenance_flag == "source_missing", "date"].dt.strftime("%Y-%m").tolist() == \
        [f"{y}-{m:02d}" for y, m in [(2015, 10), (2015, 11), (2015, 12)] + [(2016, k) for k in range(1, 7)]]


def test_walk_forward_pool_is_strictly_past():
    """Pour chaque mois evalue t : le pool d'apprentissage est strictement anterieur, ne contient pas t,
    et ne contient que des mois data_flag == ok."""
    for series in ("consommation", "production"):
        o = ifo.build_classes(ifo.load_residuals(series), 3); imp = ifo.imputed_dates(series)
        n_checked = 0
        for t in o.index:
            if not ifo.is_eval_month(o, t, imp):
                continue
            pool = ifo.pool_dates(o, t, imp)
            assert all(s < t for s in pool) and t not in pool
            assert (o.loc[pool, "data_flag"] == "ok").all()
            n_checked += 1
        assert n_checked > 50, series


def test_invalid_values_are_invalid_without_future_info():
    """La detection (<=0 ou >5x mediane) ne depend pas du futur pour les 4 mois imputes."""
    raw = pd.read_excel(RAW_ORIG, sheet_name="Dataset"); raw.columns = ["date", "v", "src"]
    s = raw.set_index(pd.to_datetime(raw["date"]))["v"]
    for d in IMPUTED_D:
        past_med = np.median(s[(s.index < d)].iloc[-12:])
        assert s[d] <= 0 or s[d] > 5 * past_med, f"{d:%Y-%m} non invalide sur la seule base du passe"


def test_threshold_ignores_x_t():
    rng = np.random.RandomState(1); tr = rng.normal(0, 5, 60)
    a1, t1 = ifo.step_if(tr, 0.0, seed=7); a2, t2 = ifo.step_if(tr, 500.0, seed=7)
    assert t1 == t2 and a2 > a1


def test_production_expected_causal():
    p = pd.read_csv(ROOT / "data/processed/production_monthly_clean.csv", parse_dates=["date"]).set_index("date")["production_gwh_clean"]
    base = causal_expected(p)["expected"]
    for i in range(36, len(p), 12):
        q = p.copy(); q.iloc[i:] *= 1.5
        assert np.isclose(causal_expected(q)["expected"].iloc[i], base.iloc[i])


def test_end_to_end_no_future_information(verbose=True):
    raw = pd.read_excel(RAW_ORIG, sheet_name="Dataset"); dcol, vcol = raw.columns[:2]
    raw[dcol] = pd.to_datetime(raw[dcol])
    _, o0 = _pipeline(raw.copy())
    csv = ifo.load_residuals("consommation")
    assert np.allclose(o0.loc[csv.index, "residual_pct"], csv["residual_pct"], atol=1e-3), "residus recalcules != CSV valide"
    o0 = ifo.build_classes(o0[o0.expected.notna()], 3)
    v_old, v_new, n_t = [], [], 0
    for t in o0.index[o0.index >= "2010-01-01"]:
        r = raw.copy(); mask = r[dcol] >= t; r.loc[mask, vcol] = r.loc[mask, vcol] * 1.5     # futur corrompu
        _, o1 = _pipeline(r)
        diff = (o0["residual_pct"] - o1.loc[o0.index, "residual_pct"]).abs() > 1e-9
        for leak_rule, bag in ((False, v_old), (True, v_new)):
            if ifo.is_eval_month(o0, t, IMPUTED_D, leak_rule) and not np.isclose(o0.at[t, "expected"], o1.at[t, "expected"]):
                bag.append(("expected_t", f"{t:%Y-%m}"))
            for s in ifo.pool_dates(o0, t, IMPUTED_D, leak_rule):
                if diff[s]:
                    bag.append(("train_row", f"{s:%Y-%m}@t={t:%Y-%m}"))
        n_t += 1
    if verbose:
        print(f"audit sur {n_t} instants de decision t : violations ancienne regle = {len(v_old)} | regle corrigee = {len(v_new)}")
    assert len(v_old) > 0, "le test n'a aucun pouvoir de detection (a verifier)"
    assert len(v_new) == 0, f"fuite residuelle : {v_new[:5]}"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("OK ", name)