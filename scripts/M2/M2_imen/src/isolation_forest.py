"""E1 : Isolation Forest (V1 = residual_pct seul), en walk-forward.

Principe (aucune information posterieure a t-1 n'est utilisee pour decider du mois t) :
  pour chaque mois evalue t
    1. jeu d'apprentissage T_t = mois s < t autorises (classe O, sans fuite, voir plus bas), >= 36 lignes ;
    2. IF est entraine sur T_t seulement ;
    3. le seuil est un quantile (1-c) des scores des lignes de T_t (jamais de x_t) ;
    4. on score t (non utilise pour l'apprentissage) et on le marque si score > seuil.

Classes de mois (colonne data_flag de results/csv/residus_*.csv) :
  O : data_flag == 'ok'                                   -> autorise pour l'apprentissage
  P : O et reference_uses_flagged == False et sans fuite  -> mois dont on evalue le score
Regle anti-fuite (verifiee dans tests/test_data_and_methods.py) :
  la valeur imputee d (data_validation.py) vaut moyenne(x[d-12], x[d+12]) : elle contient x[d+12].
  Le residu du mois s depend des 48 mois precedents. A l'instant de decision t, le residu de s
  est donc contamine par le futur si une valeur imputee d verifie  s-48 <= d <= s-1  et  d+12 >= t.
  Ces lignes sont exclues (pour s = t : le mois evalue lui-meme).

Injection d'anomalies synthetiques (test demande par le PDF) : pour la graine principale, chaque mois evalue est aussi
score avec une valeur reelle multipliee par (1 +/- 5, 10, 20 %), le modele et le seuil restant ceux appris sur le passe
propre. Les scores sont enregistres (e1_v1_injection_scores_*.csv) ; precision/rappel/F1 sont calcules dans export_contract.py.

Ensembles : A = commun V1/V2/V3 (s, s-1, s-2, s-3 en classe O)  ->  ensemble principal
            B = large, V1 seulement (aucune condition sur les retards)  ->  complementaire
Usage (depuis le dossier M2_imen/) :  python src/isolation_forest.py
"""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[1]
CSV, FIG = ROOT / "results/csv", ROOT / "results/figures"

IMPUTE_LEAD, LOOKBACK = 12, 48       # voir docstring
MIN_TRAIN = 36
CS = (0.02, 0.05, 0.10)              # budgets de marquage c
N_TREES, MAIN_SEED, N_SEEDS = 200, 42, 20
INJ = [(+1, 5), (+1, 10), (+1, 20), (-1, 5), (-1, 10), (-1, 20)]      # (signe, amplitude en %)
inj_name = lambda sg, m: f"a_inj_{'p' if sg > 0 else 'm'}{m:02d}"
cname = lambda c: f"c{int(round(c * 100)):02d}"


# ---------------------------------------------------------------- donnees et classes
def imputed_dates(series: str) -> list:
    """Mois imputes (data_flag == imputed_value) lus dans les residus : plus de liste ecrite en dur."""
    df = pd.read_csv(CSV / f"residus_{series}.csv", parse_dates=["date"], keep_default_na=False)
    return list(df.loc[df["data_flag"] == "imputed_value", "date"])


def load_residuals(series: str) -> pd.DataFrame:
    df = pd.read_csv(CSV / f"residus_{series}.csv", parse_dates=["date"], keep_default_na=False)
    df = df.replace({"expected": {"": np.nan}, "residual_pct": {"": np.nan}})
    for c in ("actual", "expected", "residual", "residual_pct"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["reference_uses_flagged"] = df["reference_uses_flagged"].astype(str).str.lower().eq("true")
    return df.set_index("date").loc[lambda d: d["expected"].notna()].copy()


def build_classes(o: pd.DataFrame, n_lags: int) -> pd.DataFrame:
    o = o.copy()
    ok = o["data_flag"] == "ok"
    lag_ok = pd.Series(True, index=o.index)
    for k in range(1, n_lags + 1):
        lag_ok &= ok.shift(k, fill_value=False)
    o["is_O"] = ok & lag_ok
    o["is_P"] = o["is_O"] & ~o["reference_uses_flagged"]
    return o


def leaks_future(s, t, imputed) -> bool:
    """Le residu du mois s, utilise a l'instant de decision t (s <= t), contient-il de l'information >= t ?"""
    lo, hi, lead = s - pd.DateOffset(months=LOOKBACK), s - pd.DateOffset(months=1), pd.DateOffset(months=IMPUTE_LEAD)
    return any(lo <= d <= hi and d + lead >= t for d in imputed)


def is_eval_month(o, t, imputed, leak_rule=True) -> bool:
    return bool(o.at[t, "is_P"]) and not (leak_rule and leaks_future(t, t, imputed))


def pool_dates(o, t, imputed, leak_rule=True) -> list:
    return [s for s in o.index[o.index < t]
            if o.at[s, "is_O"] and not (leak_rule and leaks_future(s, t, imputed))]


# ---------------------------------------------------------------- un pas de walk-forward
def step_if(x_train: np.ndarray, x_t: float, seed: int, cs=CS):
    """Entraine IF sur x_train ; renvoie (score de x_t, seuils par c). Seuils calcules SANS x_t."""
    a_t, taus, _ = step_if_inj(x_train, x_t, seed, [], cs)
    return a_t, taus


def step_if_inj(x_train: np.ndarray, x_t: float, seed: int, extra, cs=CS):
    """Comme step_if, et score aussi les valeurs `extra` (anomalies injectees) avec le MEME modele et les MEMES seuils."""
    X = x_train.reshape(-1, 1)
    model = IsolationForest(n_estimators=N_TREES, max_samples="auto", contamination="auto",
                            random_state=seed).fit(X)
    a_train = -model.score_samples(X)                    # plus grand = plus isole
    taus = {c: float(np.quantile(a_train, 1 - c)) for c in cs}
    a_all = -model.score_samples(np.array([x_t] + list(extra), dtype=float).reshape(-1, 1))
    return float(a_all[0]), taus, a_all[1:]


# ---------------------------------------------------------------- walk-forward complet
def run_set(series: str, n_lags: int, seeds: list):
    imputed = imputed_dates(series)
    o = build_classes(load_residuals(series), n_lags)
    rows, inj_rows, seed_flags = [], [], {c: [] for c in CS}
    for t in o.index:
        if not is_eval_month(o, t, imputed):
            continue
        pool = pool_dates(o, t, imputed)
        if len(pool) < MIN_TRAIN:
            continue
        x_tr = o.loc[pool, "residual_pct"].to_numpy(); x_t = float(o.at[t, "residual_pct"])
        ratio = float(o.at[t, "actual"] / o.at[t, "expected"])
        x_inj = [100 * ((1 + sg * m / 100) * ratio - 1) for sg, m in INJ]       # residual_pct apres injection
        a_main, tau_main, a_inj = step_if_inj(x_tr, x_t, seeds[0], x_inj)
        res = [(a_main, tau_main)] + [step_if(x_tr, x_t, s) for s in seeds[1:]]
        inj_rows.append({"date": t, **{inj_name(sg, m): float(a) for (sg, m), a in zip(INJ, a_inj)}})
        rec = {"date": t, "residual_pct": x_t, "sign": "+" if x_t >= 0 else "-", "data_flag": o.at[t, "data_flag"],
               "provenance_flag": o.at[t, "provenance_flag"], "n_train": len(pool), "if_score": a_main}
        for c in CS:
            k = cname(c)
            rec[f"if_tau_{k}"] = tau_main[c]; rec[f"if_flag_{k}"] = int(a_main > tau_main[c])
            rec[f"if_freq_seeds_{k}"] = float(np.mean([a > tau[c] for a, tau in res]))
            seed_flags[c].append([a > tau[c] for a, tau in res])
        rows.append(rec)
    return pd.DataFrame(rows), {c: np.array(v) for c, v in seed_flags.items()}, pd.DataFrame(inj_rows)


def jaccard(a: np.ndarray, b: np.ndarray) -> float:
    u = (a | b).sum()
    return 1.0 if u == 0 else float((a & b).sum() / u)


def summarize(series: str, label: str, df: pd.DataFrame, seed_flags: dict) -> list:
    out = []
    for c in CS:
        k = cname(c)
        f_if = df[f"if_flag_{k}"].astype(bool).to_numpy()
        sf = seed_flags[c]; n_seeds = sf.shape[1] if sf.size else 0
        pair = [jaccard(sf[:, i], sf[:, j]) for i in range(n_seeds) for j in range(i + 1, n_seeds)]
        out.append({"series": series, "set": label, "c": c, "n_eval": len(df), "expected_flags": round(c * len(df), 1),
                    "n_IF": int(f_if.sum()),
                    "IF_n_flagged_min_over_seeds": int(sf.sum(axis=0).min()) if n_seeds > 1 else np.nan,
                    "IF_n_flagged_max_over_seeds": int(sf.sum(axis=0).max()) if n_seeds > 1 else np.nan,
                    "IF_mean_pairwise_jaccard_seeds": round(float(np.mean(pair)), 3) if pair else np.nan})
    return out


def plot(series: str, df: pd.DataFrame) -> None:
    """Courbe INTERROMPUE aux mois non evalues (pas de segment droit au-dessus d'un trou) ; mois a provenance
    douteuse ombres ; mois marques entoures."""
    full = pd.date_range(df["date"].min(), df["date"].max(), freq="MS")
    d = df.set_index("date").reindex(full)
    fig, ax = plt.subplots(figsize=(14, 4.8))
    ax.plot(d.index, d["residual_pct"], lw=.9, color="gray", marker=".", ms=3)       # NaN => trou visible
    ax.axhline(0, color="k", lw=.5)
    shaded = d["provenance_flag"].fillna("ok").isin(["non_raw_precision", "source_missing"])
    for t in d.index[shaded.to_numpy()]:
        ax.axvspan(t, t + pd.DateOffset(months=1), color="orange", alpha=.25, lw=0)
    ax.plot([], [], color="orange", alpha=.4, lw=8, label="provenance a verifier (provenance_flag)")
    f = df[df["if_flag_c05"] == 1]
    ax.scatter(f["date"], f["residual_pct"], s=110, facecolors="none", edgecolors="red", label="IF (c=5%) : candidat, non confirme")
    ax.set_title(f"E1 V1 (Isolation Forest) - {series} : mois evalues (ensemble A) ; trous = mois non evalues")
    ax.set_ylabel("residu (%)"); ax.legend(loc="upper left"); plt.tight_layout(); plt.savefig(FIG / f"e1_v1_{series}.png", dpi=110); plt.close()


def main() -> None:
    CSV.mkdir(parents=True, exist_ok=True); FIG.mkdir(parents=True, exist_ok=True)
    seeds = [MAIN_SEED + i for i in range(N_SEEDS)]
    summary = []
    for series in ("consommation", "production"):
        for label, n_lags, sd in (("A_commun", 3, seeds), ("B_large", 0, seeds[:1])):
            df, sflags, inj = run_set(series, n_lags, sd)
            df.round({c: 4 for c in df.columns if c != "date" and df[c].dtype.kind == "f"}).to_csv(CSV / f"e1_v1_scores_{series}_{label}.csv", index=False)
            if label == "A_commun":
                inj.round({c: 5 for c in inj.columns if c != "date"}).to_csv(CSV / f"e1_v1_injection_scores_{series}.csv", index=False)
            summary += summarize(series, label, df, sflags)
            if label == "A_commun":
                plot(series, df)
                print(f"[{series} A] IF c=5%: {df.loc[df['if_flag_c05'] == 1, 'date'].dt.strftime('%Y-%m').tolist()}")
            print(f"{series} {label}: {len(df)} mois evalues ({df.date.min():%Y-%m} -> {df.date.max():%Y-%m})", flush=True)
    s = pd.DataFrame(summary); s.to_csv(CSV / "e1_v1_summary.csv", index=False)
    print(s.to_string(index=False))


if __name__ == "__main__":
    main()