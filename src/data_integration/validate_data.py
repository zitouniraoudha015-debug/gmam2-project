import pandas as pd


def validate_inputs(data):
    """Valide la structure et la cohérence des données M1, M3 et M4."""

    required_columns = {
        "demand": ["month", "forecast_gwh"],
        "benchmark": [
            "country", "technology", "cost_per_mwh",
            "co2_t_per_mwh", "capacity_factor"
        ],
        "reference": [
            "technology", "installed_capacity_mw",
            "avg_available_capacity_mw", "generation_gwh"
        ]
    }

    errors = []

    # 1. Vérification des sources et des colonnes
    for name, columns in required_columns.items():

        if name not in data:
            errors.append(f"Source manquante : {name}")
            continue

        missing = set(columns) - set(data[name].columns)

        if missing:
            errors.append(f"{name}: colonnes manquantes : {missing}")

    if errors:
        raise ValueError("\n".join(errors))

    demand = data["demand"]
    benchmark = data["benchmark"]
    reference = data["reference"]

    # 2. Vérification des types numériques
    numeric_columns = {
        "demand": ["forecast_gwh"],
        "benchmark": [
            "cost_per_mwh", "co2_t_per_mwh", "capacity_factor"
        ],
        "reference": [
            "installed_capacity_mw",
            "avg_available_capacity_mw",
            "generation_gwh"
        ]
    }

    for name, columns in numeric_columns.items():

        for column in columns:

            converted = pd.to_numeric(data[name][column], errors="coerce")

            if converted.isna().any():
                errors.append(
                    f"{name}: valeurs manquantes ou non numériques dans {column}."
                )
            elif not converted.map(lambda x: pd.notna(x) and abs(x) != float("inf")).all():
                errors.append(f"{name}: valeurs non finies dans {column}.")

    if errors:
        raise ValueError("\n".join(errors))

    # 3. Validation de M1
    if (demand["forecast_gwh"] <= 0).any():
        errors.append("M1: les prévisions doivent être positives.")

    if demand["month"].isna().any() or demand["month"].duplicated().any():
        errors.append("M1: mois manquants ou dupliqués.")

    months = pd.to_datetime(
        demand["month"], errors="coerce"
    )

    if months.isna().any():
        errors.append("M1: format de mois invalide. Format attendu : YYYY-MM.")

    # 4. Validation de M3
    if benchmark[["country", "technology"]].isna().any().any():
        errors.append("M3: pays ou technologie manquant.")

    if benchmark.duplicated(["country", "technology"]).any():
        errors.append("M3: doublons pays-technologie détectés.")

    if (benchmark["cost_per_mwh"] <= 0).any():
        errors.append("M3: les coûts doivent être positifs.")

    if (benchmark["co2_t_per_mwh"] < 0).any():
        errors.append("M3: les émissions ne peuvent pas être négatives.")

    if not benchmark["capacity_factor"].between(0, 1).all():
        errors.append("M3: facteur de charge invalide.")

    # 5. Validation de la référence 2024
    if reference["technology"].isna().any():
        errors.append("Référence 2024: technologie manquante.")

    if reference["technology"].duplicated().any():
        errors.append("Référence 2024: technologies dupliquées.")

    for column in [
        "installed_capacity_mw",
        "avg_available_capacity_mw",
        "generation_gwh"
    ]:
        if (reference[column] < 0).any():
            errors.append(f"Référence 2024: valeurs négatives dans {column}.")

    if (
        reference["avg_available_capacity_mw"]
        > reference["installed_capacity_mw"]
    ).any():
        errors.append(
            "Référence 2024: capacité disponible supérieure à la capacité installée."
        )

    if errors:
        raise ValueError("\n".join(errors))

    return True

