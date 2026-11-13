# =====================================================================
# TEIP - M3 member A deliverables (card texts in French: the application is in French) (Google Colab, one cell)
#   data/models_output/m3/country_profiler/country_benchmark.csv   master table: country x indicator over the comparison window
#   data/models_output/m3/country_profiler/country_profiles.csv    content of the country cards for the interface (long format)
#   data/models_output/m3/country_profiler/countries_reference.csv adds window_completeness, data_gate, data_gate_reason (NO CANDIDATE/VERIFIED/REJECTED here:
#                                      those statuses belong to country_references.csv, step 7 of M3)
#   data/models_output/m3/country_profiler/metadata/m3_design.json, m3_window_check.csv, m3_columns.csv
# Reads data/clean/countries_energy.csv and countries_reference.csv. 
# =====================================================================
import os, json, hashlib, datetime as dt
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

DEFAULT_INPUT = Path(r"C:\Users\Adam\Desktop\TEIP\data\models_input\m3")
DEFAULT_OUTPUT = Path(r"C:\Users\Adam\Desktop\TEIP\data\models_output\m3")
TARGET = "TUN"
WINDOW_CANDIDATES = [(2010, 2024), (2015, 2024), (2018, 2022)]   # preference order: longest first (project rule)
MIN_YEAR_SHARE = 0.80      # an indicator is usable in a window if >= 80% of its years exist (one gap year in 15 is fine)
GATE_PASS, GATE_PARTIAL = 0.90, 0.70
CORE = ["electricity_demand_twh", "electricity_demand_per_capita", "gas_share_electricity", "renewables_share_electricity",
        "power_co2_intensity", "gdp_per_capita_constant_usd", "industry_value_added_share_gdp", "urban_population_share",
        "primary_energy_per_capita", "population"]            # same core list as the data build
STRUCTURAL = ["gas_share_electricity", "electricity_demand_per_capita", "gdp_per_capita_constant_usd",
              "industry_value_added_share_gdp", "power_co2_intensity"]   # indicators named in the M3 similarity step
LOG_IND = {"electricity_demand_per_capita", "gdp_per_capita_constant_usd"}
KEY_CARD = [  # (indicator, label shown on the card; the application is in French)
    ("gdp_per_capita_constant_usd", "PIB par habitant", "le PIB par habitant"),
    ("industry_value_added_share_gdp", "Part de l'industrie dans le PIB", "la part de l'industrie dans le PIB"),
    ("electricity_demand_per_capita", "Demande d'électricité par habitant", "la demande d'électricité par habitant"),
    ("primary_energy_per_capita", "Énergie primaire par habitant", "l'énergie primaire par habitant"),
    ("electricity_intensity_of_gdp", "Électricité par unité de PIB", "l'intensité électrique du PIB"),
    ("electricity_demand_growth", "Croissance de la demande d'électricité", "la croissance de la demande d'électricité"),
    ("gas_share_electricity", "Part du gaz dans l'électricité", "la part du gaz dans l'électricité"),
    ("renewables_share_electricity", "Part des renouvelables dans l'électricité", "la part des renouvelables dans l'électricité"),
    ("fossil_share_electricity", "Part des fossiles dans l'électricité", "la part des fossiles dans l'électricité"),
    ("power_co2_intensity", "CO2 par kWh d'électricité", "le CO2 par kWh d'électricité"),
    ("net_electricity_imports_share_demand", "Part des importations nettes dans la demande", "la part des importations nettes dans la demande")]
FR_COUNTRY = {"Tunisia": "Tunisie", "Algeria": "Algérie", "Egypt": "Égypte", "Libya": "Libye", "Morocco": "Maroc", "Jordan": "Jordanie",
              "Turkiye": "Turquie", "Azerbaijan": "Azerbaïdjan", "Moldova": "Moldavie", "Italy": "Italie", "Spain": "Espagne",
              "Thailand": "Thaïlande", "Mexico": "Mexique", "France": "France"}
FR_REGION = {"North Africa": "Afrique du Nord", "Middle East": "Moyen-Orient", "Europe/Asia": "Europe / Asie", "Caucasus": "Caucase",
             "Eastern Europe": "Europe de l'Est", "Southern Europe": "Europe du Sud", "Southeast Asia": "Asie du Sud-Est",
             "Latin America": "Amérique latine", "Western Europe": "Europe de l'Ouest"}
FR_ROLE = {"target": "pays étudié", "comparator": "pays de comparaison"}
def fr_rank(phrase, k, high):
    """French agreement: 'le ...' is masculine (le PIB), everything else here is feminine (la part, l'énergie, l'intensité)."""
    m = phrase.startswith("le ")
    art = "le" if m else "la"
    adj = ("élevé" if m else "élevée") if high else ("faible")
    nth = "" if k == 1 else f"{k}e "
    return f"{art} {nth}plus {adj}"


def main():
    parser = argparse.ArgumentParser(description="TEIP M3-A - descriptive country benchmark")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="Folder containing countries_energy.csv and countries_reference.csv")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="M3 output root (writes country_profiler/ within it)")
    args = parser.parse_args()
    input_dir, output_root = args.input, args.output
    output_dir = output_root / "country_profiler"
    metadata_dir = output_dir / "metadata"
    for filename in ("countries_energy.csv", "countries_reference.csv"):
        if not (input_dir / filename).is_file():
            parser.error(f"Missing required input: {input_dir / filename}")
    output_dir.mkdir(parents=True, exist_ok=True)
    metadata_dir.mkdir(parents=True, exist_ok=True)
    print(f"[M3-A] input={input_dir} output={output_dir}")
    NOW = dt.datetime.now(dt.timezone.utc)



    df = pd.read_csv(input_dir / "countries_energy.csv", usecols=["country", "year", "indicator", "value", "unit", "quality_flag"])

    ref = pd.read_csv(input_dir / "countries_reference.csv")

    for c in ["completeness", "window_completeness", "data_gate", "data_gate_reason", "status", "status_reason", "peer_tier", "distance_to_tun"]:

        if c in ref.columns:

            ref = ref.drop(columns=c)

    countries = ref["country"].tolist()

    units = df.drop_duplicates("indicator").set_index("indicator")["unit"].to_dict()

    sha = hashlib.sha256(open(input_dir / "countries_energy.csv", "rb").read()).hexdigest()[:12]

    RUN_ID = f"m3-{NOW.strftime('%Y%m%dT%H%M%SZ')}-{sha[:8]}"

    VERSION = "m3-benchmark-1.0"



    # ----------------------------- 1. choose the window from the coverage -----------------------------

    def usable_table(w):

        n = w[1] - w[0] + 1

        sub = df[df["indicator"].isin(CORE) & df["year"].between(*w)]

        c = sub.groupby(["country", "indicator"])["year"].nunique().unstack().reindex(index=countries, columns=CORE).fillna(0)

        return c / n



    cov_rows, chosen = [], None

    for w in WINDOW_CANDIDATES:

        u = usable_table(w)

        ok = bool((u >= MIN_YEAR_SHARE).all().all())

        full = bool((u >= 1.0).all().all())

        worst = u.stack().sort_values().head(1)

        cov_rows.append(dict(window=f"{w[0]}-{w[1]}", years=w[1] - w[0] + 1, all_core_indicators_usable=ok, every_year_present=full,

                             lowest_coverage=round(float(worst.iloc[0]), 3), where=f"{worst.index[0][0]} / {worst.index[0][1]}"))

        if ok and chosen is None:

            chosen = w

    if chosen is None:

        raise RuntimeError("M3 FAILED: no candidate window has every core indicator usable for every country (see m3_window_check.csv)")

    W0, W1 = chosen

    NY = W1 - W0 + 1

    print(f"Comparison window chosen from the coverage table: {W0}-{W1}")



    # ----------------------------- 2. country_benchmark -----------------------------

    sub = df[df["year"].between(W0, W1)]

    rows = []

    for (c, ind), g in sub.groupby(["country", "indicator"]):

        g = g.sort_values("year")

        n = g["year"].nunique()

        if n < int(np.ceil(MIN_YEAR_SHARE * NY)):

            continue                                   # not enough years: no row (missing = no row)

        x, y = g["year"].to_numpy(float), g["value"].to_numpy(float)

        mean, med = float(y.mean()), float(np.median(y))

        slope = float(np.polyfit(x, y, 1)[0]) if n >= 8 else np.nan

        rows.append(dict(country=c, indicator=ind, unit=units.get(ind, ""), mean_window=mean, median_window=med,

                         trend_per_year=slope, trend_pct_per_year=(slope / abs(mean) * 100) if (mean != 0 and not np.isnan(slope)) else np.nan,

                         n_years=n, coverage=round(n / NY, 3)))

    bm = pd.DataFrame(rows)

    def per_ind(g):

        g = g.copy()

        g["n_countries"] = len(g)

        g["rank_high_to_low"] = g["mean_window"].rank(ascending=False, method="min").astype(int)

        sd = g["mean_window"].std(ddof=0)

        t = g.loc[g["country"] == TARGET, "mean_window"]

        if len(t) and sd > 0:

            g["diff_vs_tun"] = g["mean_window"] - float(t.iloc[0])

            g["distance_to_tun"] = (g["diff_vs_tun"].abs() / sd)

        else:

            g["diff_vs_tun"] = np.nan; g["distance_to_tun"] = np.nan

        return g

    bm = pd.concat([per_ind(g) for _, g in bm.groupby("indicator")], ignore_index=True)

    bm.insert(0, "window_end", W1); bm.insert(0, "window_start", W0)

    bm.insert(0, "model_version", VERSION); bm.insert(0, "dataset_version", sha); bm.insert(0, "run_id", RUN_ID)

    cols = ["run_id", "dataset_version", "model_version", "country", "indicator", "unit", "window_start", "window_end", "mean_window",

            "median_window", "trend_per_year", "trend_pct_per_year", "rank_high_to_low", "n_countries", "diff_vs_tun", "distance_to_tun", "n_years", "coverage"]

    for c in ["mean_window", "median_window", "trend_per_year", "trend_pct_per_year", "diff_vs_tun", "distance_to_tun"]:

        bm[c] = bm[c].round(6)

    bm = bm[cols].sort_values(["indicator", "rank_high_to_low", "country"]).reset_index(drop=True)

    bm.to_csv(output_dir / "country_benchmark.csv", index=False, encoding="utf-8", lineterminator="\n")



    # ----------------------------- 3. data gate in countries_reference -----------------------------

    u = usable_table((W0, W1))

    comp = (u >= MIN_YEAR_SHARE).mean(axis=1)

    gate, why = {}, {}

    for c in countries:

        lack = [i for i in CORE if u.loc[c, i] < MIN_YEAR_SHARE]

        if comp[c] >= GATE_PASS:

            gate[c] = "PASS"; why[c] = f"{int(round(comp[c] * len(CORE)))}/{len(CORE)} core indicators usable in {W0}-{W1}"

        elif comp[c] >= GATE_PARTIAL:

            gate[c] = "PARTIAL"; why[c] = f"incomplete ({comp[c]:.0%}); missing: {', '.join(lack)}"

        else:

            gate[c] = "FAIL"; why[c] = f"too many gaps ({comp[c]:.0%}); missing: {', '.join(lack)}"

    ref["window_completeness"] = ref["country"].map(comp.round(3))

    ref["data_gate"] = ref["country"].map(gate)

    ref["data_gate_reason"] = ref["country"].map(why)

    ref.to_csv(output_dir / "countries_reference.csv", index=False, encoding="utf-8", lineterminator="\n")



    # ----------------------------- 4. country_profiles (long format, English, for the interface) -----------------------------

    latest = (df[(df["quality_flag"] == "observed")].sort_values("year").groupby(["country", "indicator"]).tail(1)

              .set_index(["country", "indicator"])[["year", "value"]])

    bmi = bm.set_index(["country", "indicator"])

    prof = []

    def add(c, section, field, label, **kw):

        prof.append(dict(run_id=RUN_ID, country=c, section=section, field=field, label=label, **kw))

    for _, r in ref.iterrows():

        c = r["country"]

        add(c, "identity", "country_name", "Pays", text=FR_COUNTRY.get(r["country_name"], r["country_name"]))

        add(c, "identity", "region", "Région", text=FR_REGION.get(r["region"], r["region"]))

        add(c, "identity", "role", "Rôle dans la comparaison", text=FR_ROLE.get(r["role"], r["role"]))

        add(c, "identity", "window", "Fenêtre de comparaison", text=f"{W0}-{W1}")

        add(c, "identity", "data_gate", "Couverture des données dans la fenêtre", text=f"{r['data_gate']} ({r['window_completeness']:.0%})")

        highs = []

        for ind, label, phrase in KEY_CARD:

            if (c, ind) not in bmi.index:

                continue

            b = bmi.loc[(c, ind)]

            lv = latest.loc[(c, ind)] if (c, ind) in latest.index else None

            add(c, "key_indicators", ind, label, value=b["mean_window"], unit=b["unit"], rank=int(b["rank_high_to_low"]), n_countries=int(b["n_countries"]),

                trend_pct_per_year=b["trend_pct_per_year"], latest_year=(int(lv["year"]) if lv is not None else np.nan),

                latest_value=(float(lv["value"]) if lv is not None else np.nan), distance_to_tun=b["distance_to_tun"])

            n, k = int(b["n_countries"]), int(b["rank_high_to_low"])

            if k <= 3:

                highs.append((k, label, f"{phrase[0].upper() + phrase[1:]} : {fr_rank(phrase, k, True)} des {n} pays"))

            elif n - k + 1 <= 3:

                j = n - k + 1

                highs.append((j, label, f"{phrase[0].upper() + phrase[1:]} : {fr_rank(phrase, j, False)} des {n} pays"))

        for _, lab, txt in sorted(highs, key=lambda h: h[0])[:4]:

            add(c, "highlights", "rank_extreme", lab, text=f"{txt} (moyenne {W0}-{W1})")

    pf = pd.DataFrame(prof)

    for col in ["value", "rank", "n_countries", "trend_pct_per_year", "latest_year", "latest_value", "distance_to_tun", "text", "unit"]:

        if col not in pf.columns:

            pf[col] = np.nan

    pf = pf[["run_id", "country", "section", "field", "label", "value", "unit", "rank", "n_countries", "trend_pct_per_year",

             "latest_year", "latest_value", "distance_to_tun", "text"]]

    for col in ["value", "trend_pct_per_year", "latest_value", "distance_to_tun"]:

        pf[col] = pf[col].round(6)

    for col in ["rank", "n_countries", "latest_year"]:

        pf[col] = pf[col].astype("Int64")

    pf.to_csv(output_dir / "country_profiles.csv", index=False, encoding="utf-8", lineterminator="\n")



    # ----------------------------- 5. window check (does the choice of window change the picture?) -----------------------------

    def structural_distance(w):

        s = df[df["indicator"].isin(STRUCTURAL) & df["year"].between(*w)]

        m = s.groupby(["country", "indicator"])["value"].mean().unstack().reindex(index=countries, columns=STRUCTURAL)

        for i in LOG_IND:

            m[i] = np.log1p(m[i])

        z = (m - m.mean()) / m.std(ddof=0)

        return np.sqrt(((z - z.loc[TARGET]) ** 2).mean(axis=1)).drop(TARGET).dropna().sort_values()

    main_d = structural_distance((W0, W1))

    chk = []

    for w in WINDOW_CANDIDATES + [(2015, 2019), (2020, 2024)]:

        d = structural_distance(w)

        common = main_d.index.intersection(d.index)

        chk.append(dict(window=f"{w[0]}-{w[1]}", spearman_vs_chosen=round(main_d[common].rank().corr(d[common].rank()), 3),

                        closest_5=", ".join(d.index[:5]), same_closest_5_as_chosen=set(d.index[:5]) == set(main_d.index[:5])))

    chk = pd.DataFrame(chk).drop_duplicates("window")

    cov = pd.DataFrame(cov_rows)

    out = cov.merge(chk, on="window", how="outer")

    out.to_csv(metadata_dir / "m3_window_check.csv", index=False, encoding="utf-8", lineterminator="\n")



    # ----------------------------- 6. design + column docs -----------------------------

    json.dump(dict(created_at=NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), run_id=RUN_ID, dataset_version=sha, model_version=VERSION,

                   target=TARGET, window=[W0, W1], window_rule="longest candidate (2010-2024, 2015-2024, 2018-2022) where every core indicator has >=80% of its years for every country",

                   window_candidates=[list(w) for w in WINDOW_CANDIDATES], core_indicators=CORE, structural_indicators_for_similarity=STRUCTURAL,

                   min_year_share=MIN_YEAR_SHARE, data_gate={"PASS": GATE_PASS, "PARTIAL": GATE_PARTIAL},

                   notes="Statuses CANDIDATE/VERIFIED/REJECTED belong to country_references.csv (step 7), not to data coverage. 2025 values are provisional and outside the window."),

              open(metadata_dir / "m3_design.json", "w", encoding="utf-8"), indent=2)

    COLDOC = [

     ("country_benchmark", "mean_window / median_window", "Mean and median of the indicator over the comparison window (years with a value)."),

     ("country_benchmark", "trend_per_year / trend_pct_per_year", "Linear trend over the window, in the indicator unit per year and in % of the mean per year (empty if fewer than 8 years)."),

     ("country_benchmark", "trend_pct_per_year note", "Not meaningful for indicators that are already rates or shares (growth, volatility): read trend_per_year for those."),

     ("country_benchmark", "rank_high_to_low / n_countries", "Rank among the countries that have the indicator (1 = highest); no value judgement."),

     ("country_benchmark", "diff_vs_tun / distance_to_tun", "Mean minus Tunisia's mean; and the absolute difference in standard deviations across countries."),

     ("country_benchmark", "n_years / coverage", "Years with a value in the window and their share of the window."),

     ("country_benchmark", "run_id / dataset_version / model_version", "Traceability: run, hash of countries_energy.csv, model version."),

     ("country_profiles", "section", "identity, key_indicators or highlights (card blocks)."),

     ("country_profiles", "value / latest_value / latest_year", "Window average; last observed (non-provisional) value and its year."),

     ("country_profiles", "text", "Texte de la fiche en français (identité et points saillants automatiques d'après les rangs)."),

     ("countries_reference", "window_completeness / data_gate / data_gate_reason", "Share of core indicators usable in the window and PASS / PARTIAL / FAIL."),

    ]

    pd.DataFrame(COLDOC, columns=["table", "column", "description"]).to_csv(metadata_dir / "m3_columns.csv", index=False, encoding="utf-8", lineterminator="\n")



    pd.set_option("display.width", 220, "display.max_colwidth", 80)

    print("\n=== WINDOW CHECK ===\n", out.to_string(index=False))

    print("\n=== DATA GATE ===\n", ref[["country", "window_completeness", "data_gate", "data_gate_reason"]].to_string(index=False))

    print(f"\ncountry_benchmark.csv: {len(bm):,} rows, {bm['indicator'].nunique()} indicators; country_profiles.csv: {len(pf):,} rows")

    print("\n=== TUNISIA CARD (highlights) ===\n", pf[(pf.country == TARGET) & (pf.section == "highlights")][["label", "text"]].to_string(index=False))


if __name__ == "__main__":
    main()
