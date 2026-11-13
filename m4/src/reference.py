# 2024 l annee de refernece khaterha l annee la plus riche 
from pathlib import Path
import pandas as pd


# Racine du projet M4
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Fichiers de référence 2024
CAPACITY_FILE = PROJECT_ROOT / "data" / "reference_capacity_2024.csv"
BALANCE_FILE = PROJECT_ROOT / "data" / "reference_balance_2024.csv"


def load_reference_data():
    """
    Charge les données de référence du système électrique tunisien en 2024.
    """

    capacities = pd.read_csv(CAPACITY_FILE)
    balance = pd.read_csv(BALANCE_FILE)

    return capacities, balance

#tahseb les indicateurs apacité totale installée, production totale issue du fichier technologique, production nationale publiée et énergie injectée.wo zeda l ecart 
def calculate_reference_indicators(capacities, balance):

    total_capacity = capacities["capacity_mw"].sum()
    total_generation = capacities["generation_gwh"].sum()

    national_production = balance.loc[
        balance["indicator"] == "national_production", "value"
    ].iloc[0]

    energy_injected = balance.loc[
        balance["indicator"] == "energy_injected_ht", "value"
    ].iloc[0]

    indicators = {
        "total_capacity_mw": total_capacity,
        "technology_generation_gwh": total_generation,
        "national_production_gwh": national_production,
        "energy_injected_gwh": energy_injected,
        "technology_scope_gap_gwh": total_generation - national_production
    }

    return indicators

# lkol technologie  facteur de charge=f(prod annuel,capacite moyenne)
def validate_capacity_factors(capacities):

    result = capacities.copy()

    result["calculated_capacity_factor"] = (
        result["generation_gwh"] * 1000
        / (result["avg_capacity_mw"] * 8760)
    )

    result["factor_difference"] = (
        result["capacity_factor"]
        - result["calculated_capacity_factor"]
    )

    return result


def calculate_electricity_balance(balance):

    national_production = balance.loc[
        balance["indicator"] == "national_production", "value"
    ].iloc[0]

    sonelgaz = balance.loc[
        balance["indicator"] == "steg_sonelgaz_exchange_purchases", "value"
    ].iloc[0]

    gecol = balance.loc[
        balance["indicator"] == "gecol_exchange_purchases", "value"
    ].iloc[0]

    energy_injected = balance.loc[
        balance["indicator"] == "energy_injected_ht", "value"
    ].iloc[0]

    calculated_injection = national_production + sonelgaz + gecol

    balance_gap = energy_injected - calculated_injection

    return {
        "national_production_gwh": national_production,
        "sonelgaz_exchange_purchases_gwh": sonelgaz,
        "gecol_exchange_purchases_gwh": gecol,
        "calculated_injection_gwh": calculated_injection,
        "observed_injection_gwh": energy_injected,
        "balance_gap_gwh": balance_gap
    }
    