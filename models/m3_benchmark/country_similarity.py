#!/usr/bin/env python3
"""
TEIP - M3, member B: structural benchmark (steps 1 to 4).

Inputs  (only these, nothing else is read):
    country_benchmark.csv    window means / trends / ranks, 2010-2024, produced by M3-A
    countries_reference.csv  country names, regions, data_gate
    countries_energy.csv     annual series (used for the trajectory measure and for consistency checks)

Outputs (written next to this script, or to --out):
    country_clusters.csv         deliverable: country, group, stability (+ extra columns)
    similarity_ranking.csv       deliverable: ranking by distance to TUN, structural and trajectory
    coverage_map.csv             step 1: country x indicator, years with a value in the window
    harmonization_checks.csv     step 1: units, window, run_id, missing indicators
    group_profiles.csv           step 3: mean of each variable per group (k=2 and k=3)
    descriptive_benchmark.csv    step 2: levels, trends, ranks for the six themes
    clustering_k_selection.csv   step 3: silhouette by k and algorithm, ARI k-means vs Ward
    stability_tests.csv          step 3-4: every perturbation that was run
    pca_loadings.csv, pca_scores.csv, pca_clusters.png   step 3: PCA reading

Note: in similarity_ranking.csv, `distance` is a standardised distance (no unit) when measure = structural and
root-mean-square gap in percentage points when measure = trajectory. Always filter on `measure` first;
never sort or compare the two together.

Usage: python country_similarity.py --data <folder with the three CSVs> --out <folder>
"""
import argparse
import hashlib
import math
import warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, silhouette_samples, silhouette_score

warnings.filterwarnings("ignore")

TARGET = "TUN"
SEED = 42

# 5 structural indicators fixed by the project sheet (step 4)
STRUCTURAL = [
    "gas_share_electricity",
    "electricity_demand_per_capita",
    "gdp_per_capita_constant_usd",
    "industry_value_added_share_gdp",
    "power_co2_intensity",
]
# Clustering variables: the 10 core indicators of m3_design.json minus the two pure size
# variables (electricity_demand_twh, population), which would group countries by size.
CLUSTER_VARS = [
    "electricity_demand_per_capita",
    "gas_share_electricity",
    "renewables_share_electricity",
    "power_co2_intensity",
    "gdp_per_capita_constant_usd",
    "industry_value_added_share_gdp",
    "urban_population_share",
    "primary_energy_per_capita",
]
LOG_VARS = ["gdp_per_capita_constant_usd", "electricity_demand_per_capita", "primary_energy_per_capita"]
# Close substitutes used in the similarity stability test
SWAPS = {
    "gas_share_electricity": "fossil_share_electricity",
    "power_co2_intensity": "low_carbon_share_electricity",
    "electricity_demand_per_capita": "primary_energy_per_capita",
}
TRAJ_YEARS = (2011, 2024)  # annual growth needs the previous year; 2025 is provisional
# readable labels (French) for the interface
LABEL_ART = {
    "gas_share_electricity": "la part du gaz dans l'électricité",
    "electricity_demand_per_capita": "la demande d'électricité par habitant",
    "gdp_per_capita_constant_usd": "le PIB par habitant",
    "industry_value_added_share_gdp": "la part de l'industrie dans le PIB",
    "power_co2_intensity": "l'intensité CO₂ de l'électricité",
    "fossil_share_electricity": "la part des fossiles dans l'électricité",
    "low_carbon_share_electricity": "la part bas carbone dans l'électricité",
    "renewables_share_electricity": "la part des renouvelables dans l'électricité",
    "urban_population_share": "la part de population urbaine",
    "primary_energy_per_capita": "l'énergie primaire par habitant",
    "electricity_demand_growth": "la croissance annuelle de la demande",
}
LABEL_NOUN = {k: v.split(" ", 1)[1] if v.startswith(("la ", "le ", "l'")) is False else
              (v[2:] if v.startswith("l'") else v.split(" ", 1)[1]) for k, v in LABEL_ART.items()}


def fr(x, nd=2):
    return f"{x:.{nd}f}".replace(".", ",")


def join_fr(items):
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " et " + items[-1]


def describe_group(zmean, thr=0.4, top=3):
    """Short French description of a group from the mean z-score of each variable
    (relative to the average of the 14 countries)."""
    strong = zmean[zmean.abs() >= thr].sort_values(key=lambda x: -x.abs()).head(top)
    if strong.empty:
        return "proche de la moyenne des 14 pays sur la plupart des indicateurs"
    parts = [f"{LABEL_NOUN[v]} {'au-dessus' if z > 0 else 'en dessous'} de la moyenne" for v, z in strong.items()]
    return "; ".join(parts)


RATE_INDICATORS = ["electricity_demand_growth", "gdp_growth"]
DESCRIPTIVE = {
    "demand per capita": ["electricity_demand_per_capita"],
    "growth": ["electricity_demand_growth", "gdp_growth"],
    "gas share": ["gas_share_electricity"],
    "renewables": ["renewables_share_electricity", "solar_share_electricity", "wind_share_electricity"],
    "CO2 intensity": ["power_co2_intensity"],
    "imports": ["net_electricity_imports_share_demand", "net_electricity_imports_twh"],
}


# ----------------------------------------------------------------------------- helpers
def zscore(df):
    """Standardise columns with the population standard deviation (same convention as
    distance_to_tun in country_benchmark.csv)."""
    sd = df.std(ddof=0).replace(0, np.nan)
    return (df - df.mean()) / sd


def robust_z(df):
    med = df.median()
    mad = (df - med).abs().median().replace(0, np.nan)
    return (df - med) / (1.4826 * mad)


def euclid_to_target(z):
    diff = z - z.loc[TARGET]
    return np.sqrt((diff ** 2).sum(axis=1)).drop(TARGET)


def rank_of(dist):
    return dist.rank(method="min").astype(int)


def wide(bench, col, indicators):
    return bench.pivot(index="country", columns="indicator", values=col)[indicators]


def relabel(labels, order_by):
    """Number clusters G1..Gk by ascending mean of order_by (deterministic, no assumption
    about where Tunisia sits)."""
    s = pd.Series(labels, index=order_by.index)
    ordered = s.groupby(s).apply(lambda g: order_by.loc[g.index].mean()).sort_values().index
    mapping = {old: f"G{i + 1}" for i, old in enumerate(ordered)}
    return s.map(mapping)


def kmeans_labels(X, k):
    return KMeans(n_clusters=k, n_init=100, random_state=SEED).fit_predict(X)


def ward_labels(X, k):
    return fcluster(linkage(X, method="ward"), t=k, criterion="maxclust") - 1


def mates_jaccard(ref, other):
    """Per country: Jaccard index between its cluster-mates in the reference partition and in
    another partition (1 = identical neighbourhood)."""
    out = {}
    for c in ref.index:
        a = set(ref.index[ref == ref[c]])
        b = set(other.index[other == other[c]])
        out[c] = len(a & b) / len(a | b)
    return pd.Series(out)


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", "--input", type=Path, default=Path(r"C:\Users\Adam\Desktop\TEIP\data\models_input\m3"), help="original M3 input CSV directory")
    ap.add_argument("--out", "--output", type=Path, default=Path(r"C:\Users\Adam\Desktop\TEIP\data\models_output\m3"), help="M3 result root")
    a = ap.parse_args()
    data, root = Path(a.data), Path(a.out)
    out = root / "country_similarity"
    out.mkdir(parents=True, exist_ok=True)
    benchmark_path = root / "country_profiler" / "country_benchmark.csv"
    reference_path = root / "country_profiler" / "countries_reference.csv"
    energy_path = data / "countries_energy.csv"
    missing = [p for p in (benchmark_path, reference_path, energy_path) if not p.is_file()]
    if missing:
        ap.error("Missing required input(s): " + ", ".join(map(str, missing)) +
                 ". Run `py country_profiler.py` first to generate benchmark and enriched reference files.")
    print(f"[M3-B] input={data} output={out}")
    bench = pd.read_csv(benchmark_path)
    ref = pd.read_csv(reference_path)
    energy = pd.read_csv(energy_path)

    src_run = bench["run_id"].iloc[0]
    dataset_version = bench["dataset_version"].iloc[0]
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    h = hashlib.sha1(
        (dataset_version + "".join(map(str, sorted(CLUSTER_VARS + STRUCTURAL)))).encode()
    ).hexdigest()[:8]
    run_id = f"m3b-{ts}-{h}"
    model_version = "m3-structural-1.1"
    trace = dict(run_id=run_id, dataset_version=dataset_version, model_version=model_version)

    countries = list(ref["country"])
    name = dict(zip(ref["country"], ref["country_name"]))
    indicators = sorted(bench["indicator"].unique())

    # ------------------------------------------------------------------ step 1: harmonisation
    checks = []
    checks.append(("single_run_id_in_source", bench["run_id"].nunique() == 1, src_run))
    checks.append(("single_dataset_version", bench["dataset_version"].nunique() == 1, dataset_version))
    w = (int(bench.window_start.min()), int(bench.window_end.max()))
    checks.append(("same_window_for_all_rows",
                   bench.window_start.nunique() == 1 and bench.window_end.nunique() == 1, f"{w[0]}-{w[1]}"))
    checks.append(("2025_provisional_values_outside_window", w[1] <= 2024, f"window_end={w[1]}"))
    mu = bench.groupby("indicator")["unit"].nunique()
    checks.append(("one_unit_per_indicator", bool((mu == 1).all()),
                   "all consistent" if (mu == 1).all() else ", ".join(mu[mu > 1].index)))
    checks.append(("countries_match_reference", set(bench.country) == set(countries),
                   f"{bench.country.nunique()} countries"))
    checks.append(("no_missing_mean_window", int(bench.mean_window.isna().sum()) == 0,
                   f"{int(bench.mean_window.isna().sum())} missing"))
    checks.append(("min_years_with_value_per_row", True, f"{int(bench.n_years.min())} of {w[1] - w[0] + 1}"))
    dup = int(bench.duplicated(["country", "indicator"]).sum())
    checks.append(("no_duplicate_country_indicator", dup == 0, f"{dup} duplicates"))
    gate = ref.set_index("country")["data_gate"]
    checks.append(("data_gate_all_PASS", bool((gate == "PASS").all()), ", ".join(f"{c}:{g}" for c, g in gate.items() if g != "PASS") or "14/14 PASS"))
    need = sorted(set(STRUCTURAL + CLUSTER_VARS + list(SWAPS.values())))
    have = bench.groupby("indicator")["country"].nunique()
    full = [i for i in need if have.get(i, 0) == len(countries)]
    checks.append(("variables_used_complete_for_14_countries", len(full) == len(need),
                   f"{len(full)}/{len(need)} variables"))
    assert len(full) == len(need), f"Incomplete variables: {set(need) - set(full)}"
    # consistency with the annual data
    sha = hashlib.sha256(energy_path.read_bytes()).hexdigest()[:12]
    checks.append(("countries_energy_sha256_equals_dataset_version", sha == dataset_version, f"{sha} vs {dataset_version}"))
    wm = (energy[energy.year.between(w[0], w[1])].groupby(["country", "indicator"])["value"].mean()
          .rename("recomputed").reset_index())
    chk = bench.merge(wm, on=["country", "indicator"], how="left")
    maxdiff = float((chk.mean_window - chk.recomputed).abs().max())
    checks.append(("window_means_recomputed_from_countries_energy", bool(chk.recomputed.notna().all() and maxdiff < 1e-4),
                   f"max abs difference = {maxdiff:.1e} over {len(chk)} rows"))
    miss_tun = sorted(set(indicators) - set(bench[bench.country == TARGET].indicator))
    checks.append(("indicators_missing_for_TUN_(not_used)", True, ", ".join(miss_tun) or "none"))
    pd.DataFrame(checks, columns=["check", "passed", "detail"]).to_csv(out / "harmonization_checks.csv", index=False)

    cov = bench.pivot(index="country", columns="indicator", values="n_years").reindex(countries)
    cov.insert(0, "n_indicators_available", cov.notna().sum(axis=1))
    cov.insert(0, "country_name", [name[c] for c in cov.index])
    cov.reset_index().to_csv(out / "coverage_map.csv", index=False)

    # ------------------------------------------------------------------ step 2: descriptive
    rows = []
    for theme, inds in DESCRIPTIVE.items():
        for ind in inds:
            d = bench[bench.indicator == ind]
            for _, r in d.iterrows():
                rows.append(dict(theme=theme, indicator=ind, unit=r.unit, country=r.country,
                                 country_name=name[r.country], mean_window=r.mean_window,
                                 trend_per_year=r.trend_per_year, trend_pct_per_year=r.trend_pct_per_year,
                                 rank_high_to_low=r.rank_high_to_low, n_countries=r.n_countries,
                                 diff_vs_tun=r.diff_vs_tun, window=f"{w[0]}-{w[1]}",
                                 is_target=r.country == TARGET, **trace))
    desc = pd.DataFrame(rows).sort_values(["theme", "indicator", "rank_high_to_low"])
    # a trend in % of a growth rate (a percentage of a percentage) is meaningless: leave it empty
    desc.loc[desc.indicator.isin(RATE_INDICATORS), "trend_pct_per_year"] = np.nan
    desc.to_csv(out / "descriptive_benchmark.csv", index=False)

    # ------------------------------------------------------------------ step 3: clustering
    M = wide(bench, "mean_window", CLUSTER_VARS).reindex(countries)
    Z = zscore(M)
    ks = range(2, 7)
    ksel = []
    for k in ks:
        lk, lw = kmeans_labels(Z.values, k), ward_labels(Z.values, k)
        ksel.append(dict(k=k,
                         silhouette_kmeans=silhouette_score(Z.values, lk),
                         silhouette_ward=silhouette_score(Z.values, lw),
                         ari_kmeans_vs_ward=adjusted_rand_score(lk, lw),
                         min_cluster_size_kmeans=int(np.bincount(lk).min())))
    ksel = pd.DataFrame(ksel)
    k_star = int(ksel.loc[ksel.silhouette_kmeans.idxmax(), "k"])
    ksel["chosen"] = ksel.k == k_star
    ksel.to_csv(out / "clustering_k_selection.csv", index=False)

    order_var = M["gdp_per_capita_constant_usd"]
    ref_km = relabel(kmeans_labels(Z.values, k_star), order_var)
    ref_km.index = countries
    ref_hc = relabel(ward_labels(Z.values, k_star), order_var)
    ref_hc.index = countries
    sil = pd.Series(silhouette_samples(Z.values, ref_km.values), index=countries)
    # finer reading at k=3 (best non-trivial k: k>=4 produces singleton clusters)
    km3 = relabel(kmeans_labels(Z.values, 3), order_var)
    km3.index = countries
    zmean2 = Z.groupby(ref_km).mean()
    zmean3 = Z.groupby(km3).mean()
    desc2 = {g: describe_group(zmean2.loc[g]) for g in zmean2.index}
    desc3 = {g: describe_group(zmean3.loc[g]) for g in zmean3.index}
    prof = []
    for kk, lab, zm in ((k_star, ref_km, zmean2), (3, km3, zmean3)):
        mm = M.groupby(lab).mean()
        for g in mm.index:
            for v in CLUSTER_VARS:
                prof.append(dict(k=kk, group=g, variable=v, mean=round(float(mm.loc[g, v]), 3),
                                 mean_z=round(float(zm.loc[g, v]), 3), n_countries=int((lab == g).sum()),
                                 countries=";".join(lab.index[lab == g])))
    pd.DataFrame(prof).assign(**trace).to_csv(out / "group_profiles.csv", index=False)

    # perturbations: drop one variable, log variant, both algorithms, same k
    pert = []

    def run_pert(label, Xp):
        for algo, fn in (("kmeans", kmeans_labels), ("ward", ward_labels)):
            lab = pd.Series(fn(Xp.values, k_star), index=countries)
            pert.append(dict(test=f"{label} | {algo}", labels=lab))

    for v in CLUSTER_VARS:
        run_pert(f"drop {v}", zscore(M.drop(columns=v)))
    Mlog = M.copy()
    Mlog[LOG_VARS] = np.log(Mlog[LOG_VARS])
    run_pert("log of per-capita variables", zscore(Mlog))
    run_pert("only the 5 structural indicators", zscore(M[STRUCTURAL]))
    run_pert("robust scaling (median/MAD)", robust_z(M))

    stab_cols, test_rows = [], []
    for p in pert:
        j = mates_jaccard(ref_km, p["labels"])
        stab_cols.append(j)
        test_rows.append(dict(analysis="clustering", test=p["test"],
                              ari_vs_reference=adjusted_rand_score(ref_km, p["labels"]),
                              tun_mates_unchanged=bool(
                                  set(ref_km.index[ref_km == ref_km[TARGET]])
                                  == set(p["labels"].index[p["labels"] == p["labels"][TARGET]])),
                              top5_unchanged=np.nan, spearman_vs_reference=np.nan))
    stab = pd.concat(stab_cols, axis=1).mean(axis=1)

    # robustness to k: ARI between reference k* and k*-1, k*+1 (not folded into the per-country score)
    for k in ks:
        if k != k_star:
            lab = pd.Series(kmeans_labels(Z.values, k), index=countries)
            test_rows.append(dict(analysis="clustering_other_k", test=f"k-means k={k} vs k={k_star}",
                                  ari_vs_reference=adjusted_rand_score(ref_km, lab),
                                  tun_mates_unchanged=np.nan, top5_unchanged=np.nan, spearman_vs_reference=np.nan))

    pca = PCA(n_components=min(4, Z.shape[1])).fit(Z.values)
    scores = pd.DataFrame(pca.transform(Z.values), index=countries, columns=[f"PC{i + 1}" for i in range(pca.n_components_)])
    loadings = pd.DataFrame(pca.components_.T, index=CLUSTER_VARS, columns=scores.columns)
    loadings.loc["explained_variance_ratio"] = pca.explained_variance_ratio_
    loadings.reset_index().rename(columns={"index": "variable"}).to_csv(out / "pca_loadings.csv", index=False)
    scores.reset_index().rename(columns={"index": "country"}).to_csv(out / "pca_scores.csv", index=False)

    tun_mates = sorted(ref_km.index[(ref_km == ref_km[TARGET]) & (ref_km.index != TARGET)])
    clusters = pd.DataFrame({
        "country": countries,
        "country_name": [name[c] for c in countries],
        "group": ref_km.values,
        "group_description_fr": ref_km.map(desc2).values,
        "stability": stab.reindex(countries).round(3).values,
        "group_k3": km3.values,
        "group_k3_description_fr": km3.map(desc3).values,
        "group_hierarchical": ref_hc.values,
        "agrees_with_hierarchical": [bool(
            set(ref_km.index[ref_km == ref_km[c]]) == set(ref_hc.index[ref_hc == ref_hc[c]])) for c in countries],
        "silhouette_country": sil.round(3).values,
        "k": k_star,
        "silhouette_mean": round(float(sil.mean()), 3),
        "ari_kmeans_vs_hierarchical": round(float(adjusted_rand_score(ref_km, ref_hc)), 3),
        "pc1": scores["PC1"].round(3).values,
        "pc2": scores["PC2"].round(3).values,
        "variables": ";".join(CLUSTER_VARS),
        "window": f"{w[0]}-{w[1]}",
        "status": "SUCCEEDED",
        **trace,
    })
    clusters["stability_definition"] = (
        "mean Jaccard index of the country's cluster-mates across %d perturbations "
        "(drop-one-variable, log, robust scaling, 5 structural only; k-means and Ward; same k)" % len(pert))
    clusters.to_csv(out / "country_clusters.csv", index=False)

    # PCA figure
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(8, 6))
        palette = plt.cm.tab10.colors
        for i, g in enumerate(sorted(ref_km.unique())):
            idx = ref_km.index[ref_km == g]
            ax.scatter(scores.loc[idx, "PC1"], scores.loc[idx, "PC2"], s=90, color=palette[i], label=g)
        for c in countries:
            ax.annotate(c, (scores.loc[c, "PC1"], scores.loc[c, "PC2"]), xytext=(5, 4), textcoords="offset points",
                        fontweight="bold" if c == TARGET else None)
        ax.axhline(0, color="grey", lw=.5); ax.axvline(0, color="grey", lw=.5)
        ax.set_xlabel(f"CP1 ({pca.explained_variance_ratio_[0]:.0%} de la variance)".replace("%", " %"))
        ax.set_ylabel(f"CP2 ({pca.explained_variance_ratio_[1]:.0%} de la variance)".replace("%", " %"))
        ax.set_title(f"ACP de {len(CLUSTER_VARS)} indicateurs standardisés, moyennes {w[0]}-{w[1]} (k-means, k={k_star})")
        ax.legend(title="groupe")
        fig.tight_layout(); fig.savefig(out / "pca_clusters.png", dpi=150); plt.close(fig)
    except Exception as e:  # figure is optional
        print("figure skipped:", e)

    # ------------------------------------------------------------------ step 4: similarity
    # 4a structural: standardised Euclidean distance on the 5 structural window means
    Ms = wide(bench, "mean_window", STRUCTURAL).reindex(countries)
    base = euclid_to_target(zscore(Ms))
    base_rank = rank_of(base)
    base_top5 = set(base_rank[base_rank <= 5].index)

    def variants_structural():
        v = {}
        for s in STRUCTURAL:
            v[f"drop {s}"] = euclid_to_target(zscore(Ms.drop(columns=s)))
        for s, repl in SWAPS.items():
            cols = [repl if c == s else c for c in STRUCTURAL]
            Mx = wide(bench, "mean_window", sorted(set(cols))).reindex(countries)[cols]
            v[f"swap {s} -> {repl}"] = euclid_to_target(zscore(Mx))
        Ml = Ms.copy()
        Ml[["gdp_per_capita_constant_usd", "electricity_demand_per_capita"]] = np.log(
            Ml[["gdp_per_capita_constant_usd", "electricity_demand_per_capita"]])
        v["log of gdp and demand per capita"] = euclid_to_target(zscore(Ml))
        v["robust scaling (median/MAD)"] = euclid_to_target(robust_z(Ms))
        v["ranks instead of values"] = euclid_to_target(zscore(Ms.rank()))
        return v

    EXTRA = ["correlation", "rmse_pp", "rank_by_correlation", "largest_gap_year", "corr_min_tests", "corr_max_tests"]

    def build_ranking(measure, Zbase, dist, rk, top5, variants):
        """Structural measure: standardised Euclidean distance on the window means."""
        d = Zbase.loc[TARGET]
        gaps = (Zbase - d).abs().drop(TARGET)
        rks = pd.DataFrame({k: rank_of(s) for k, s in variants.items()})
        for k, s in variants.items():
            test_rows.append(dict(analysis=f"similarity_{measure}", test=k,
                                  ari_vs_reference=np.nan, tun_mates_unchanged=np.nan,
                                  top5_unchanged=bool(set(rank_of(s)[rank_of(s) <= 5].index) == top5),
                                  spearman_vs_reference=float(pd.Series(rank_of(s)).corr(pd.Series(rk), method="spearman"))))
        rows = []
        for c in dist.sort_values().index:
            g = gaps.loc[c].sort_values()
            in_top5 = int(sum(c in set(rank_of(s)[rank_of(s) <= 5].index) for s in variants.values()))
            close, far = list(g.index[:2]), g.index[-1]
            rows.append(dict(
                country=c, country_name=name[c], measure=measure, rank=int(rk[c]),
                distance=round(float(dist[c]), 4),
                closest_variables=";".join(close),
                most_different_variable=far,
                closest_variables_fr=join_fr([LABEL_ART[v] for v in close]),
                most_different_variable_fr=LABEL_ART[far],
                summary_fr=f"Proche de la Tunisie sur {join_fr([LABEL_ART[v] for v in close])} ; "
                           f"plus grand écart sur {LABEL_ART[far]}.",
                z_gap_by_variable=";".join(f"{v}={g[v]:.2f}" for v in g.sort_values().index),
                in_top5=bool(c in top5),
                rank_min_tests=int(min(rk[c], rks.loc[c].min())),
                rank_max_tests=int(max(rk[c], rks.loc[c].max())),
                top5_share_tests=f"{in_top5}/{len(variants)}",
                n_variables=len(Zbase.columns), variables=";".join(Zbase.columns),
                window=f"{w[0]}-{w[1]}", status="SUCCEEDED", **trace))
        return rows

    # 4b trajectory: annual electricity_demand_growth (percent per year), 2011-2024.
    # Distance = root mean squared gap to Tunisia in percentage points; correlation = Pearson with Tunisia.
    y0, y1 = TRAJ_YEARS
    G = (energy[(energy.indicator == "electricity_demand_growth") & energy.year.between(y0, y1)]
         .pivot(index="year", columns="country", values="value").reindex(columns=countries))
    n_years = y1 - y0 + 1
    assert G.shape == (n_years, len(countries)) and G.notna().all().all(), "incomplete annual growth series"
    prov = energy[(energy.indicator == "electricity_demand_growth") & energy.year.between(y0, y1)
                  & (energy.quality_flag != "observed")]
    assert prov.empty, "provisional values inside the trajectory window"

    def traj_stats(Gx):
        gap = Gx.drop(columns=TARGET).sub(Gx[TARGET], axis=0)
        return Gx.drop(columns=TARGET).corrwith(Gx[TARGET]), np.sqrt((gap ** 2).mean())

    corr0, rmse0 = traj_stats(G)
    trk = rank_of(rmse0)
    ttop5 = set(trk[trk <= 5].index)
    loyo = {f"drop year {y}": traj_stats(G.drop(index=y)) for y in G.index}  # leave one year out
    lrk = pd.DataFrame({k: rank_of(v[1]) for k, v in loyo.items()})
    lcorr = pd.DataFrame({k: v[0] for k, v in loyo.items()})
    for k, (cr, rm) in loyo.items():
        r = rank_of(rm)
        test_rows.append(dict(analysis="similarity_trajectory", test=k, ari_vs_reference=np.nan,
                              tun_mates_unchanged=np.nan, top5_unchanged=bool(set(r[r <= 5].index) == ttop5),
                              spearman_vs_reference=float(pd.Series(r).corr(pd.Series(trk), method="spearman"))))
    corr_rank = corr0.rank(ascending=False, method="min").astype("Int64")
    traj_rows = []
    for c in rmse0.sort_values().index:
        gap = (G[c] - G[TARGET])
        gy = int(gap.abs().idxmax())
        n5 = int(sum(c in set(rank_of(loyo[k][1])[rank_of(loyo[k][1]) <= 5].index) for k in loyo))
        traj_rows.append(dict(
            country=c, country_name=name[c], measure="trajectory", rank=int(trk[c]),
            distance=round(float(rmse0[c]), 4),
            closest_variables="electricity_demand_growth", most_different_variable="",
            closest_variables_fr=LABEL_ART["electricity_demand_growth"], most_different_variable_fr="",
            summary_fr=(f"Évolution annuelle de la demande {'proche' if c in ttop5 else 'moins proche'} de celle de la Tunisie "
                        f"({y0}-{y1}) : corrélation {fr(corr0[c])}, écart moyen {fr(rmse0[c], 1)} points de pourcentage ; "
                        f"plus grand écart en {gy}."),
            z_gap_by_variable="", in_top5=bool(c in ttop5),
            rank_min_tests=int(min(trk[c], lrk.loc[c].min())), rank_max_tests=int(max(trk[c], lrk.loc[c].max())),
            top5_share_tests=f"{n5}/{len(loyo)}", n_variables=1, variables="electricity_demand_growth",
            window=f"{y0}-{y1}", status="SUCCEEDED",
            correlation=round(float(corr0[c]), 4), rmse_pp=round(float(rmse0[c]), 4),
            rank_by_correlation=(int(corr_rank[c]) if pd.notna(corr_rank[c]) else pd.NA), largest_gap_year=gy,
            corr_min_tests=round(float(min(corr0[c], lcorr.loc[c].min())), 4),
            corr_max_tests=round(float(max(corr0[c], lcorr.loc[c].max())), 4), **trace))

    rank_rows = build_ranking("structural", zscore(Ms), base, base_rank, base_top5, variants_structural())
    rank_rows += traj_rows
    sim = pd.DataFrame(rank_rows)
    for c in ("rank_by_correlation", "largest_gap_year"):
        sim[c] = sim[c].astype("Int64")
    sim.to_csv(out / "similarity_ranking.csv", index=False)
    pd.DataFrame(test_rows).to_csv(out / "stability_tests.csv", index=False)

    # ------------------------------------------------------------------ console summary
    print(f"run_id = {run_id}  (source {src_run})")
    print(f"\nk selection:\n{ksel.round(3).to_string(index=False)}")
    print(f"\nchosen k = {k_star}; Tunisia's group-mates: {tun_mates}")
    print(clusters[["country", "group", "stability", "group_hierarchical", "silhouette_country"]].sort_values("group").to_string(index=False))
    print(f"\nPCA explained variance: {np.round(pca.explained_variance_ratio_, 3)}")
    for m in ("structural", "trajectory"):
        print(f"\n{m}:")
        print(sim[sim.measure == m][["rank", "country", "distance", "closest_variables", "rank_min_tests", "rank_max_tests", "top5_share_tests"] + (["correlation", "rank_by_correlation"] if m == "trajectory" else [])].to_string(index=False))


if __name__ == "__main__":
    main()