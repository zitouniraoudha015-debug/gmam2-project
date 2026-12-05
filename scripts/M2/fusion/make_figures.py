#!/usr/bin/env python3
"""Graphiques de la fusion M2 (reproductibles).

Usage : python make_figures.py --m2-root CHEMIN_M2   (après fusion_m2.py et validate_fusion.py)
Sorties : fusion/output/figures/*.png
"""
import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fusion_m2 as fm  # noqa: E402

# Palette Okabe-Ito (lisible en daltonisme) + formes différentes (pas seulement la couleur)
C_CONF, C_PAIR, C_UNI, C_GREY = "#D55E00", "#E69F00", "#0072B2", "#999999"
LABEL = {"consumption": "Consommation", "production": "Production"}
UNIT = "GWh"


def get_values(m2: Path, series: str) -> pd.Series:
    """Série observée : STL (actual_gwh) ; pour les mois antérieurs à STL, valeurs du fichier Z."""
    cfg = fm.SERIES[series]
    s = pd.read_csv(m2 / cfg["stl_csv"]).set_index("month")["actual_gwh"]
    z = pd.read_excel(m2 / cfg["z_xlsx"])
    z.index = [f"{int(y)}-{int(m):02d}" for y, m in zip(z["Annee"], z["Mois"])]
    other = [c for c in z.columns if c not in ("Annee", "Mois", "Seuil", "Residu", "Z_robuste", "Anomalie")]
    if other:
        extra = z[other[0]]
        s = pd.concat([extra[~extra.index.isin(s.index)], s]).sort_index()
    s.index = pd.to_datetime(s.index + "-01")
    return s


def fig_timeline(m2, out, series):
    cfg = fm.SERIES[series]
    f = pd.read_csv(out / cfg["out"])
    f["ts"] = pd.to_datetime(f["date"])
    vals = get_values(m2, series)
    fig, (ax, ax2) = plt.subplots(2, 1, figsize=(15, 8), sharex=True, gridspec_kw={"height_ratios": [3.2, 1.3], "hspace": 0.06})
    ax.plot(vals.index, vals.values, color="#444444", lw=1.1, zorder=1)
    ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2020-06-30"), color="#cccccc", alpha=0.45, lw=0)
    if series == "consumption":
        ax.axvspan(pd.Timestamp("2022-04-01"), pd.Timestamp("2026-06-30"), facecolor="none", edgecolor="#888888", hatch="///", lw=0, alpha=0.35)
    for sub, (col, mk, sz, lab) in {
        "conf": (C_CONF, "o", 95, "Confirmée (IF + au moins un autre)"),
        "pair": (C_PAIR, "s", 60, "Candidate : paire STL + Z"),
        "uni": (C_UNI, "D", 38, "Candidate : signal unique"),
    }.items():
        if sub == "conf":
            d = f[f.final_status == "anomalie_confirmee"]
        elif sub == "pair":
            d = f[f.candidate_type.fillna("").str.startswith("paire")]
        else:
            d = f[f.candidate_type.fillna("").str.startswith("signal_unique")]
        d = d[d.ts.isin(vals.index)]
        ax.scatter(d.ts, vals.loc[d.ts].values, c=col, marker=mk, s=sz, edgecolor="black", linewidth=0.6, zorder=3)
    ax.set_ylabel(f"{LABEL[series]} ({UNIT}/mois)")
    ax.set_title(f"Anomalies finales de la fusion M2 — {LABEL[series]} (Tunisie)", fontsize=14, weight="bold")
    handles = [Line2D([], [], marker="o", ls="", mfc=C_CONF, mec="k", ms=9, label="Confirmée (IF + au moins un autre)"),
               Line2D([], [], marker="s", ls="", mfc=C_PAIR, mec="k", ms=8, label="Candidate : paire STL + Z"),
               Line2D([], [], marker="D", ls="", mfc=C_UNI, mec="k", ms=7, label="Candidate : signal unique"),
               Patch(fc="#cccccc", alpha=0.6, label="Fenêtre COVID 2020-03→06")]
    if series == "consumption":
        handles.append(Patch(fc="none", ec="#888888", hatch="///", label="Série proxy (STL seul)"))
    ax.legend(handles=handles, loc="upper left", fontsize=9, framealpha=0.95)
    ax.grid(alpha=0.25)
    # bande disponibilité / signaux
    rows = [("IF", "if_available", "if_anomaly"), ("STL", "stl_available", "stl_anomaly"), ("Z robuste", "z_robust_available", "z_robust_anomaly")]
    for i, (name, av, fl) in enumerate(rows):
        y = 2 - i
        for _, r in f.iterrows():
            x0 = mdates.date2num(r.ts)
            if not r[av]:
                ax2.add_patch(plt.Rectangle((x0, y - 0.4), 31, 0.8, fc="#e6e6e6", ec="none", hatch="////", lw=0))
            else:
                ax2.add_patch(plt.Rectangle((x0, y - 0.4), 31, 0.8, fc=C_CONF if r[fl] == 1 else "#f7f7f7", ec="none"))
    ax2.set_yticks([2, 1, 0])
    ax2.set_yticklabels(["IF", "STL", "Z robuste"])
    ax2.set_ylim(-0.6, 2.6)
    ax2.xaxis_date()
    ax2.set_xlim(f.ts.min() - pd.Timedelta(days=20), f.ts.max() + pd.Timedelta(days=40))
    ax2.xaxis.set_major_locator(mdates.YearLocator(2))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax2.legend(handles=[Patch(fc=C_CONF, label="Détecteur signale"), Patch(fc="#f7f7f7", ec="#bbb", label="Disponible, ne signale pas"),
                        Patch(fc="#e6e6e6", hatch="////", ec="#bbb", label="INDISPONIBLE (≠ normal)")],
               loc="lower center", bbox_to_anchor=(0.5, -0.55), ncol=3, fontsize=9, frameon=False)
    ax2.set_xlabel("Mois")
    fig.savefig(out / "figures" / f"fig1_anomalies_finales_{fm.SERIES[series]['label']}.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def fig_status_by_year(out):
    fig, axes = plt.subplots(1, 2, figsize=(15, 5), sharey=False)
    for ax, series in zip(axes, fm.SERIES):
        f = pd.read_csv(out / fm.SERIES[series]["out"])
        f["year"] = f["month"].str[:4]
        f["cat"] = np.where(f.final_status == "anomalie_confirmee", "Confirmée",
                   np.where(f.candidate_type.fillna("").str.startswith("paire"), "Candidate : paire STL + Z",
                   np.where(f.final_status == "anomalie_candidate", "Candidate : signal unique", "x")))
        t = f[f.cat != "x"].groupby(["year", "cat"]).size().unstack(fill_value=0)
        t = t.reindex(sorted(f.year.unique()), fill_value=0)
        bottom = np.zeros(len(t))
        for cat, col in [("Confirmée", C_CONF), ("Candidate : paire STL + Z", C_PAIR), ("Candidate : signal unique", C_UNI)]:
            if cat in t:
                ax.bar(t.index, t[cat], bottom=bottom, color=col, edgecolor="k", linewidth=0.4, label=cat)
                bottom += t[cat].values
        ax.set_title(LABEL[series], weight="bold")
        ax.set_ylabel("Nombre de mois à diagnostiquer")
        ax.tick_params(axis="x", rotation=60)
        ax.grid(axis="y", alpha=0.25)
        ax.legend(fontsize=9)
    fig.suptitle("Mois signalés par année (confirmés + candidats)", fontsize=14, weight="bold")
    fig.tight_layout()
    fig.savefig(out / "figures" / "fig2_statuts_par_annee.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def fig_combos(out):
    c = pd.read_csv(out / "validation" / "combinaisons_signaux.csv")
    order = ["IF+STL+Z", "IF+STL", "IF+Z", "STL+Z", "IF", "STL", "Z"]
    fig, axes = plt.subplots(1, 2, figsize=(14, 4.8), sharey=True)
    for ax, ser in zip(axes, ["consommation", "production"]):
        d = c[(c.type_serie == ser) & (c.combinaison_signalants != "aucun")].set_index("combinaison_signalants").n_mois
        d = d.reindex(order, fill_value=0)
        cols = [C_CONF if ("IF" in k and "+" in k) else (C_PAIR if k == "STL+Z" else C_UNI) for k in d.index]
        ax.bar(d.index, d.values, color=cols, edgecolor="k", linewidth=0.5)
        for xi, v in enumerate(d.values):
            ax.text(xi, v + 0.2, str(v), ha="center", fontsize=10)
        n3 = int(c[c.type_serie == ser].sur_n_mois_3_detecteurs.iloc[0])
        ax.set_title(f"{ser.capitalize()} — {n3} mois avec les 3 détecteurs disponibles", weight="bold", fontsize=11)
        ax.set_xlabel("Détecteurs qui signalent")
        ax.grid(axis="y", alpha=0.25)
    axes[0].set_ylabel("Nombre de mois")
    fig.suptitle("Qui signale quoi ? La plupart des signaux viennent d'un seul détecteur", fontsize=13, weight="bold")
    fig.tight_layout()
    fig.savefig(out / "figures" / "fig4_combinaisons_signaux.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def main():
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--m2-root", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, default=here / "output")
    a = ap.parse_args()
    (a.out_dir / "figures").mkdir(parents=True, exist_ok=True)
    for s in fm.SERIES:
        fig_timeline(a.m2_root, a.out_dir, s)
    fig_status_by_year(a.out_dir)
    fig_combos(a.out_dir)
    print("Figures écrites dans", a.out_dir / "figures")


if __name__ == "__main__":
    main()
