from src.data_integration.load_data import load_inputs

data = load_inputs()

for name, dataframe in data.items():
    print(f"\n=== {name.upper()} ===")
    print("Dimensions :", dataframe.shape)
    print("Colonnes :", list(dataframe.columns))
    print(dataframe.head(3).to_string(index=False))
