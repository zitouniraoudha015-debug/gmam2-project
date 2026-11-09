from pathlib import Path
import pandas as pd


def load_inputs():
    """Charge les trois sources de données nécessaires à M4."""

    # Retrouver automatiquement la racine du projet
    project_root = Path(__file__).resolve().parents[2]

    # Définir les chemins des fichiers
    demand_path = project_root / "data/input/m1/m1_forecast.csv"
    benchmark_path = project_root / "data/input/m3/m3_benchmark.csv"
    reference_path = project_root / "data/input/reference_2024/reference_capacity_2024.csv"

    # Charger les fichiers CSV
    demand = pd.read_csv(demand_path)
    benchmark = pd.read_csv(benchmark_path)
    reference = pd.read_csv(reference_path)

    return {
        "demand": demand,
        "benchmark": benchmark,
        "reference": reference
    }
