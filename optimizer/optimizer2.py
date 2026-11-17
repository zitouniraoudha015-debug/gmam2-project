"""
Optimiseur du mix énergétique - interface Streamlit + LP (scipy.optimize.linprog)
================================================================================
Lancement :
    pip install "streamlit>=1.50" numpy pandas scipy
    streamlit run app_optimiseur.py

L'utilisateur fixe D, la pointe, le CO2 max, le budget et R_min, choisit l'objectif
(coût seul, CO2 seul, ou les deux) et obtient la combinaison optimale x.

Unités : MW, GWh, MD/an, kt CO2/an.
!!! Les paramètres avancés sont des valeurs de départ fictives : à remplacer par
    les données du projet (bilans ONEM, prévisions LSTM). !!!
"""

import numpy as np
import pandas as pd
import streamlit as st
from scipy.optimize import linprog

# x = [solar_capacity, wind_capacity, storage_capacity, gas_generation,
#      grid_investment, efficiency_investment]
VARS = [
    ("solar_capacity", "Capacité solaire", "MW"),
    ("wind_capacity", "Capacité éolienne", "MW"),
    ("storage_capacity", "Stockage", "MWh"),
    ("gas_generation", "Production au gaz", "GWh"),
    ("grid_investment", "Investissement réseau", "MD"),
    ("efficiency_investment", "Investissement efficacité", "MD"),
]

# (clé, libellé, valeur par défaut)
ADVANCED = [
    ("cf_solar", "Facteur de capacité solaire", 0.25),
    ("cf_wind", "Facteur de capacité éolien", 0.30),
    ("cf_gas", "Facteur de capacité gaz", 0.60),
    ("cc_solar", "Crédit de pointe solaire", 0.10),
    ("cc_wind", "Crédit de pointe éolien", 0.20),
    ("cc_storage", "Crédit de pointe stockage", 0.20),
    ("c_solar", "Coût solaire (MD/MW)", 0.05),
    ("c_wind", "Coût éolien (MD/MW)", 0.09),
    ("c_storage", "Coût stockage (MD/MWh)", 0.025),
    ("c_gas", "Coût gaz (MD/GWh)", 0.08),
    ("e_gas", "Émissions gaz (kt CO2/GWh)", 0.40),
    ("gamma", "Part du gaz importé", 0.60),
    ("alpha", "Efficacité (GWh évités par MD)", 3.0),
    ("storage_per_mw", "Stockage minimum (MWh/MW renouvelable)", 1.0),
    ("grid_per_mw", "Réseau minimum (MD/MW renouvelable)", 0.02),
    ("d_max", "Dépendance maximale (contrainte)", 0.45),
    ("state_ren_share", "Part renouvelable de la production de l'État", 0.0),
]


# ----------------------------------------------------------------------------
# Modèle LP
# ----------------------------------------------------------------------------
def build(p):
    """Contraintes A_ub·x <= b_ub et vecteurs d'objectifs."""
    ps, pw = p["cf_solar"] * 8.76, p["cf_wind"] * 8.76      # GWh par MW et par an
    gas_mw_per_gwh = 1000.0 / (8760.0 * p["cf_gas"])
    R, d = p["R_min"], p["d_max"]

    prod = np.array([ps, pw, 0, 1, 0, 0])
    cost = np.array([p["c_solar"], p["c_wind"], p["c_storage"], p["c_gas"], 1, 1])
    capex = np.array([p["c_solar"], p["c_wind"], p["c_storage"], 0, 1, 1])
    co2 = np.array([0, 0, 0, p["e_gas"], 0, 0])
    dep = np.array([0, 0, 0, p["gamma"], 0, 0])              # imports (GWh)

    A = np.array([
        -(prod + np.array([0, 0, 0, 0, 0, p["alpha"]])),                  # demande
        -np.array([p["cc_solar"], p["cc_wind"], p["cc_storage"],
                   gas_mw_per_gwh, 0, 0]),                               # pointe
        co2,                                                             # CO2 max
        capex,                                                           # budget
        [(R - 1) * ps, (R - 1) * pw, 0, R, 0, 0],                        # part renouv.
        [-d * ps, -d * pw, 0, p["gamma"] - d, 0, 0],                     # dépendance max
        [p["storage_per_mw"], p["storage_per_mw"], -1, 0, 0, 0],         # stockage min
        [p["grid_per_mw"], p["grid_per_mw"], 0, 0, -1, 0],               # réseau min
    ], dtype=float)
    # Production existante de l'État (fixe) : elle compte dans la demande, la pointe,
    # le CO2, la part renouvelable et la dépendance. Son coût est constant : exclu.
    S, rs = p["state_prod"], p["state_ren_share"]
    state_mw = S * 1000.0 / (8760.0 * p["cf_gas"])           # capacité équivalente (MW)
    co2_fix = p["e_gas"] * S * (1 - rs)
    dep_fix = p["gamma"] * S * (1 - rs)
    b = np.array([-(p["D"] - S), -(p["peak"] - state_mw), p["CO2_max"] - co2_fix,
                  p["budget"], S * (rs - R), d * S - dep_fix, 0, 0], dtype=float)
    return dict(A=A, b=b, cost=cost, co2=co2, dep=dep, prod=prod,
                fixed=dict(S=S, ren=S * rs, co2=co2_fix, dep=dep_fix))


def solve_lp(M, c, extra_A=None, extra_b=None):
    A, b = M["A"], M["b"]
    if extra_A is not None:
        A, b = np.vstack([A, extra_A]), np.append(b, extra_b)
    r = linprog(c, A_ub=A, b_ub=b, bounds=[(0, None)] * 6, method="highs")
    return r.x if r.success else None


def metrics(M, x):
    f = M["fixed"]
    P = M["prod"] @ x + f["S"]                               # production totale (GWh)
    ren = (M["prod"] @ x - x[3]) + f["ren"]                  # solaire + éolien + État renouvelable
    return {
        "cost": M["cost"] @ x,
        "co2": M["co2"] @ x + f["co2"],
        "imports": M["dep"] @ x + f["dep"],
        "dep_share": (M["dep"] @ x + f["dep"]) / P,
        "ren_share": ren / P,
    }


def optimize(p, mode, w=(1.0, 1.0)):
    """mode : 'cost' | 'co2' | 'both'. Renvoie (x, metrics) ou None si infaisable."""
    M = build(p)
    tie = 1e-5 * M["cost"]                       # départage les optima multiples du CO2
    single = {"cost": M["cost"], "co2": M["co2"] + tie}
    if mode in single:
        x = solve_lp(M, single[mode])
    else:                                        # somme pondérée, objectifs normalisés
        sols = [solve_lp(M, single[k]) for k in ("cost", "co2")]
        if any(s is None for s in sols):
            return None
        c = np.zeros(6)
        for k, wk in zip(("cost", "co2"), w):
            vals = [M[k] @ s for s in sols]
            c += wk * M[k] / max(max(vals) - min(vals), 1e-9)
        x = solve_lp(M, c)
    return None if x is None else (x, metrics(M, x))


def pareto(p, n=15):
    """Front coût / CO2 par ε-contrainte : min coût s.t. CO2 <= ε."""
    M = build(p)
    s_cost = solve_lp(M, M["cost"])
    s_co2 = solve_lp(M, M["co2"] + 1e-5 * M["cost"])
    if s_cost is None or s_co2 is None:
        return None
    lo, hi = M["co2"] @ s_co2, M["co2"] @ s_cost
    rows = []
    for eps in np.linspace(lo, max(hi, lo + 1e-6), n):
        x = solve_lp(M, M["cost"], extra_A=[M["co2"]], extra_b=[eps])
        if x is not None:
            m = metrics(M, x)
            rows.append({"CO2 (kt/an)": m["co2"], "Coût (MD/an)": m["cost"]})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------
# Interface Streamlit
# ----------------------------------------------------------------------------
def main():
    st.set_page_config(page_title="Optimiseur du mix énergétique", page_icon="⚡",
                       layout="wide")
    st.title("⚡ Optimiseur du mix énergétique")
    st.caption("Fixez les contraintes, choisissez l'objectif, lancez l'optimisation.")

    left, right = st.columns([1, 1.3])

    with left:
        st.subheader("1. Contraintes")
        p = {
            "D": st.number_input("Demande annuelle D (GWh)", 0.0, value=20000.0, step=500.0),
            "state_prod": st.number_input("Production annuelle de l'État (GWh)", 0.0, value=5000.0, step=500.0),
            "peak": st.number_input("Demande de pointe (MW)", 0.0, value=4500.0, step=100.0),
            "CO2_max": st.number_input("CO2 maximal (kt/an)", 0.0, value=8000.0, step=100.0),
            "budget": st.number_input("Budget d'investissement (MD/an)", 0.0, value=1500.0, step=50.0),
            "R_min": st.number_input("Part renouvelable minimale (%)", 0.0, 100.0, value=30.0) / 100,
        }

        st.subheader("2. Objectif")
        choice = st.radio("Minimiser", [
            "Le coût seulement",
            "Les émissions de CO2 seulement",
            "Le coût et le CO2 (somme pondérée)",
        ])
        mode = {"Le coût seulement": "cost",
                "Les émissions de CO2 seulement": "co2"}.get(choice, "both")
        w = (1.0, 1.0)
        if mode == "both":
            w = (st.slider("Poids du coût", 0.0, 5.0, 1.0, 0.1),
                 st.slider("Poids du CO2", 0.0, 5.0, 1.0, 0.1))

        with st.expander("Paramètres avancés (à calibrer avec vos données)"):
            for key, label, default in ADVANCED:
                p[key] = st.number_input(label, value=float(default), format="%.4f",
                                         key=key)

        run = st.button("Lancer l'optimisation", type="primary", width="stretch")
        show_pareto = st.checkbox("Afficher aussi le front de Pareto coût / CO2")

    with right:
        st.subheader("Résultat")
        if not run:
            st.info("Lancez l'optimisation pour afficher la combinaison optimale x.")
            return
        res = optimize(p, mode, w)
        if res is None:
            st.error("Aucune solution réalisable. Relâchez une contrainte : budget, "
                     "part renouvelable, CO2 maximal ou demande de pointe.")
            return
        x, m = res
        c1, c2, c3 = st.columns(3)
        c1.metric("Coût (MD/an)", f"{m['cost']:,.1f}")
        c2.metric("CO2 (kt/an)", f"{m['co2']:,.1f}")
        c3.metric("Part renouvelable", f"{m['ren_share'] * 100:.1f} %")
        c4, c5 = st.columns(2)
        c4.metric("Imports (GWh/an)", f"{m['imports']:,.1f}")
        c5.metric("Dépendance", f"{m['dep_share'] * 100:.1f} %")

        st.caption("Le coût et les capacités portent sur les nouveaux investissements ; "
                   "la production de l'État est fixe et incluse dans le CO2, la part "
                   "renouvelable et la dépendance.")
        df = pd.DataFrame({
            "Variable": [v[1] for v in VARS],
            "Unité": [v[2] for v in VARS],
            "Valeur optimale": np.round(x, 2),
        })
        st.dataframe(df, hide_index=True, width="stretch")
        st.download_button("Télécharger la solution (CSV)",
                           df.to_csv(index=False).encode("utf-8"),
                           "solution_optimale.csv", "text/csv")

        if show_pareto:
            front = pareto(p)
            if front is not None and len(front) > 1:
                st.subheader("Front de Pareto coût / CO2")
                st.line_chart(front, x="CO2 (kt/an)", y="Coût (MD/an)")


if __name__ == "__main__":
    main()