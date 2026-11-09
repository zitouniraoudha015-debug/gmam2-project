from src.data_integration.load_data import load_inputs
from src.data_integration.validate_data import validate_inputs


def test_anomaly(data, source, column, value, description):
    invalid_data = {
        name: dataframe.copy()
        for name, dataframe in data.items()
    }

    invalid_data[source].loc[0, column] = value

    try:
        validate_inputs(invalid_data)
        print(f"[FAIL] {description}: anomalie non detectee.")

    except ValueError as error:
        print(f"[PASS] {description}")
        print(f"       {error}")


def main():
    data = load_inputs()

    print("=== TESTS DE VALIDATION M4 ===\n")

    test_anomaly(
        data, "demand", "forecast_gwh", -100,
        "Prevision M1 negative"
    )

    test_anomaly(
        data, "benchmark", "capacity_factor", 1.5,
        "Facteur de charge M3 superieur a 1"
    )

    test_anomaly(
        data, "reference", "avg_available_capacity_mw", 5000,
        "Capacite disponible superieure a la capacite installee"
    )


if __name__ == "__main__":
    main()
