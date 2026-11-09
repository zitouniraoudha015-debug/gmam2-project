from src.data_integration.load_data import load_inputs


def prepare_reference(data):
    """Construit l'etat initial du systeme energetique en 2024."""

    reference = data["reference"].copy()

    # Normaliser les noms des technologies
    reference["technology"] = (
        reference["technology"]
        .str.strip()
        .str.lower()
    )

    # Calculer la capacite indisponible
    reference["unavailable_capacity_mw"] = (
        reference["installed_capacity_mw"]
        - reference["avg_available_capacity_mw"]
    )

    return reference


def main():
    data = load_inputs()

    reference = prepare_reference(data)

    print("=== ETAT INITIAL DU SYSTEME ENERGETIQUE : 2024 ===")
    print(reference.to_string(index=False))

    print("\n=== BILAN GLOBAL ===")

    print(
        "Capacite installee totale :",
        reference["installed_capacity_mw"].sum(), "MW"
    )

    print(
        "Capacite disponible totale :",
        reference["avg_available_capacity_mw"].sum(), "MW"
    )

    print(
        "Capacite indisponible totale :",
        reference["unavailable_capacity_mw"].sum(), "MW"
    )

    print(
        "Production totale :",
        reference["generation_gwh"].sum(), "GWh"
    )


if __name__ == "__main__":
    main()
