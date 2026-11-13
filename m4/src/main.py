from reference import load_reference_data
from reference import calculate_reference_indicators
from reference import validate_capacity_factors
from reference import calculate_electricity_balance

capacities, balance = load_reference_data()

print("=== CAPACITIES 2024 ===")
print(capacities)

print("\n=== ELECTRICITY BALANCE 2024 ===")
print(balance)



indicators = calculate_reference_indicators(capacities, balance)

print("\n=== REFERENCE INDICATORS 2024 ===")

for name, value in indicators.items():
    print(f"{name}: {value}")



validation = validate_capacity_factors(capacities)

print("\n=== CAPACITY FACTOR VALIDATION ===")
print(validation[
    ["technology", "capacity_factor",
     "calculated_capacity_factor", "factor_difference"]
])

balance_results = calculate_electricity_balance(balance)

print("\n=== ELECTRICITY BALANCE RECONSTRUCTION 2024 ===")

for name, value in balance_results.items():
    print(f"{name}: {value}")