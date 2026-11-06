from sklearn.model_selection import TimeSeriesSplit
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import mean_absolute_error, r2_score

# Chargement du dataset
df = pd.read_csv('master_monthly_tunisia.csv')
df['month'] = pd.to_datetime(df['month'])
df = df.sort_values('month').reset_index(drop=True)

# Features et Target (sans leakage)
exclude_cols = ['month', 'demand_gwh', 'demand_gwh_per_day', 'demand_provisional']
feature_cols = [col for col in df.columns if col not in exclude_cols and pd.api.types.is_numeric_dtype(df[col])]

X = df[feature_cols]
y = df['demand_gwh']

# TimeSeriesSplit (K-Fold mta' les séries temporelles)
tscv = TimeSeriesSplit(n_splits=5)

print("--- Résultats de la Time Series Cross-Validation (5 Folds) ---")
fold = 1
for train_index, test_index in tscv.split(X):
    X_train, X_test = X.iloc[train_index], X.iloc[test_index]
    y_train, y_test = y.iloc[train_index], y.iloc[test_index]
    
    # Entraînement du modèle XGBoost avec les mêmes paramètres
    model = xgb.XGBRegressor(
        n_estimators=100, max_depth=3, learning_rate=0.05,
        subsample=0.8, colsample_bytree=0.8, random_state=42
    )
    model.fit(X_train, y_train)
    
    # Prédiction sur le Test fold
    preds = model.predict(X_test)
    r2 = r2_score(y_test, preds)
    mape = np.mean(np.abs((y_test - preds) / y_test)) * 100
    
    print(f"Fold {fold} -> R2 : {r2:.3f} | MAPE : {mape:.2f}% (Train size: {len(X_train)} mois, Test size: {len(X_test)} mois)")
    fold += 1