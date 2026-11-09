import pandas as pd


def prepare_demand(data):
    """Prepare les previsions de demande pour M4."""

    demand = data["demand"].copy()

    # Convertir les mois en dates
    demand["month"] = pd.to_datetime(
        demand["month"],
        errors="raise"
    )

    # Trier les previsions chronologiquement
    demand = demand.sort_values("month").reset_index(drop=True)

    # Recuperer le nombre de jours de chaque mois
    demand["days_in_month"] = demand["month"].dt.days_in_month

    # Calculer la puissance moyenne necessaire en MW
    demand["average_demand_mw"] = (
        demand["forecast_gwh"] * 1000
        / (demand["days_in_month"] * 24)
    )

    return demand


def main():
    from src.data_integration.load_data import load_inputs

    data = load_inputs()
    demand = prepare_demand(data)

    print("=== DEMANDE ELECTRIQUE PREPAREE ===")
    print(
        demand[
            ["month", "forecast_gwh", "days_in_month", "average_demand_mw"]
        ].to_string(index=False)
    )

    print("\nDemande totale sur la periode :",
          demand["forecast_gwh"].sum(), "GWh")

    print("Puissance moyenne sur la periode :",
          round(demand["average_demand_mw"].mean(), 2), "MW")


if __name__ == "__main__":
    main()
