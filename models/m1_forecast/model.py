import pandas as pd
import numpy as np
import datetime
import matplotlib.pyplot as plt
from statsmodels.tsa.statespace.sarimax import SARIMAX
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import xgboost as xgb
from prophet import Prophet
from pathlib import Path

OUTPUT_DIR = Path(r"C:\Users\Adam\Desktop\TEIP\data\models_output\m1")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 1. Chargement du dataset
df = pd.read_csv(r"C:\Users\Adam\Desktop\TEIP\data\models_input\m1\master_monthly.csv")
df['month'] = pd.to_datetime(df['month'])
df = df.sort_values('month').reset_index(drop=True)

# 2. Découpage Train / Test Final (Jan 2020 - Déc 2025 vs Jan 2026 - Juin 2026)
train_df = df[df['month'] < '2026-01'].copy()
test_df = df[df['month'] >= '2026-01'].copy()

print(f"Taille Train : {len(train_df)} mois | Taille Test : {len(test_df)} mois")
y_test = test_df['demand_gwh']

# ---------------------------------------------------------
# A. BASELINE : Seasonal Naïve
# ---------------------------------------------------------
test_df['pred_snaive'] = train_df['demand_gwh'].iloc[-12:-6].values
mae_snaive = mean_absolute_error(y_test, test_df['pred_snaive'])
mape_snaive = np.mean(np.abs((y_test - test_df['pred_snaive']) / y_test)) * 100

print(f"\n--- Performance Baseline (Seasonal Naïve) ---")
print(f"MAE  : {mae_snaive:.2f} GWh | MAPE : {mape_snaive:.2f} %")

# ---------------------------------------------------------
# B. MODÈLE : SARIMAX
# ---------------------------------------------------------
exog_cols = ['cdd_18', 'hdd_18', 'working_days', 'ramadan_share']
model_sarimax = SARIMAX(
    train_df['demand_gwh'],
    exog=train_df[exog_cols],
    order=(1, 1, 1),
    seasonal_order=(1, 1, 0, 12),
    enforce_stationarity=False,
    enforce_invertibility=False
).fit(disp=False)

test_df['pred_sarimax'] = model_sarimax.predict(
    start=len(train_df), 
    end=len(train_df) + len(test_df) - 1, 
    exog=test_df[exog_cols]
).values

mae_sarimax = mean_absolute_error(y_test, test_df['pred_sarimax'])
mape_sarimax = np.mean(np.abs((y_test - test_df['pred_sarimax']) / y_test)) * 100

print(f"\n--- Performance SARIMAX ---")
print(f"MAE  : {mae_sarimax:.2f} GWh | MAPE : {mape_sarimax:.2f} %")

# ---------------------------------------------------------
# C. MODÈLE : XGBoost (Sans Target Leakage)
# ---------------------------------------------------------
# Exclusion des colonnes cibles du même mois pour éviter le data leakage
exclude_cols = ['month', 'demand_gwh', 'demand_gwh_per_day', 'demand_provisional']
feature_cols = [col for col in train_df.columns if col not in exclude_cols and pd.api.types.is_numeric_dtype(train_df[col])]

model_xgb = xgb.XGBRegressor(
    n_estimators=100, max_depth=3, learning_rate=0.05,
    subsample=0.8, colsample_bytree=0.8, random_state=42
)
model_xgb.fit(train_df[feature_cols], train_df['demand_gwh'])
test_df['pred_xgb'] = model_xgb.predict(test_df[feature_cols])

mae_xgb = mean_absolute_error(y_test, test_df['pred_xgb'])
mape_xgb = np.mean(np.abs((y_test - test_df['pred_xgb']) / y_test)) * 100

print(f"\n--- Performance XGBoost ---")
print(f"MAE  : {mae_xgb:.2f} GWh | MAPE : {mape_xgb:.2f} %")

# ---------------------------------------------------------
# D. MODÈLE : Prophet
# ---------------------------------------------------------
prophet_df = train_df[['month', 'demand_gwh']].rename(columns={'month': 'ds', 'demand_gwh': 'y'})
model_prophet = Prophet(yearly_seasonality=True, weekly_seasonality=False, daily_seasonality=False)
model_prophet.fit(prophet_df)

future_df = test_df[['month']].rename(columns={'month': 'ds'})
forecast_prophet = model_prophet.predict(future_df)
test_df['pred_prophet'] = forecast_prophet['yhat'].values

mae_prophet = mean_absolute_error(y_test, test_df['pred_prophet'])
mape_prophet = np.mean(np.abs((y_test - test_df['pred_prophet']) / y_test)) * 100

print(f"\n--- Performance Prophet ---")
print(f"MAE  : {mae_prophet:.2f} GWh | MAPE : {mape_prophet:.2f} %")

# ---------------------------------------------------------
# E. SAUVEGARDE DES RÉSIDUS OOS (Walk-Forward)
# ---------------------------------------------------------
print("\n--- Génération de oos_residuals_tunisia.csv (Walk-Forward) ---")
run_id = f"run_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
initial_train_size = 36
oos_results = []

for i in range(initial_train_size, len(df)):
    train_subset = df.iloc[:i].copy()
    test_point = df.iloc[i:i+1].copy()
    
    current_month = test_point['month'].values[0]
    actual_val = test_point['demand_gwh'].values[0]
    
    try:
        model_s_temp = SARIMAX(
            train_subset['demand_gwh'],
            order=(1, 1, 1),
            seasonal_order=(1, 1, 0, 12),
            enforce_stationarity=False,
            enforce_invertibility=False
        ).fit(disp=False)
        pred_no_events = model_s_temp.predict(start=len(train_subset), end=len(train_subset)).values[0]
    except:
        pred_no_events = train_subset['demand_gwh'].iloc[-1]
        
    model_xgb_temp = xgb.XGBRegressor(
        n_estimators=100, max_depth=3, learning_rate=0.05,
        subsample=0.8, colsample_bytree=0.8, random_state=42
    )
    model_xgb_temp.fit(train_subset[feature_cols], train_subset['demand_gwh'])
    pred_with_events = model_xgb_temp.predict(test_point[feature_cols])[0]
    
    oos_results.append({
        'month': pd.to_datetime(current_month).strftime('%Y-%m-%d'),
        'actual_gwh': actual_val,
        'expected_no_events_gwh': pred_no_events,
        'expected_with_events_gwh': pred_with_events,
        'run_id': run_id
    })

residuals_df = pd.DataFrame(oos_results)
residuals_df.to_csv(OUTPUT_DIR / "oos_residuals_tunisia.csv", index=False)
print(f"[OK] 'oos_residuals_tunisia.csv' généré avec {len(residuals_df)} lignes avec succès!")

# ---------------------------------------------------------
# F. SAUVEGARDE DES PRÉVISIONS ET MÉTRIQUES
# ---------------------------------------------------------
forecast_df = pd.DataFrame({
    'month': test_df['month'],
    'actual_gwh': test_df['demand_gwh'],
    'forecast_gwh': test_df['pred_xgb'],
    'lower_80': test_df['pred_xgb'] - 1.28 * mae_xgb,
    'upper_80': test_df['pred_xgb'] + 1.28 * mae_xgb,
    'lower_95': test_df['pred_xgb'] - 1.96 * mae_xgb,
    'upper_95': test_df['pred_xgb'] + 1.96 * mae_xgb,
    'model': 'XGBoost',
    'horizon': 'H6',
    'fold': 'final_test_2026',
    'run_id': run_id,
    'status': 'SUCCEEDED'
})
forecast_df.to_csv(OUTPUT_DIR / "forecast_monthly_tunisia.csv", index=False)
print("[OK] 'forecast_monthly_tunisia.csv' généré avec succès!")

def compute_metrics(model_name, y_true, y_pred, mae_base):
    mae = mean_absolute_error(y_true, y_pred)
    mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    mase = mae / mae_base
    r2 = r2_score(y_true, y_pred)
    
    return {
        'model': model_name,
        'MAE': round(mae, 2),
        'MAPE': round(mape, 2),
        'RMSE': round(rmse, 2),
        'MASE': round(mase, 3),
        'R2': round(r2, 3),
        'horizon': 'H6',
        'run_id': run_id
    }

metrics_data = [
    compute_metrics('Seasonal_Naive', y_test, test_df['pred_snaive'], mae_snaive),
    compute_metrics('SARIMAX',        y_test, test_df['pred_sarimax'], mae_snaive),
    compute_metrics('XGBoost',        y_test, test_df['pred_xgb'],     mae_snaive),
    compute_metrics('Prophet',        y_test, test_df['pred_prophet'], mae_snaive)
]

metrics_df = pd.DataFrame(metrics_data)
metrics_df.to_csv(OUTPUT_DIR / "forecast_metrics.csv", index=False)
print("[OK] 'forecast_metrics.csv' généré avec succès!")

print("\n--- Tableau comparatif des métriques (M1) ---")
print(metrics_df.to_string(index=False))

# ---------------------------------------------------------
# G. FEATURE IMPORTANCE & VÉRIFICATION OVERFITTING (Train vs Test)
# ---------------------------------------------------------
print("\n--- Calcul de la Feature Importance (XGBoost) ---")
importance_scores = model_xgb.feature_importances_
feature_imp_df = pd.DataFrame({
    'feature': feature_cols,
    'importance': importance_scores
}).sort_values(by='importance', ascending=False)

feature_imp_df.to_csv(r"C:\Users\Adam\Desktop\TEIP\data\models_output\m1\feature_importance_model1.csv", index=False)
print("[OK] 'feature_importance_model1.csv' généré avec succès!")

print("\nTop 5 des variables les plus influentes :")
print(feature_imp_df.head(5))

# Vérification Overfitting : Comparaison Train / Test
train_preds = model_xgb.predict(train_df[feature_cols])
mae_train = mean_absolute_error(train_df['demand_gwh'], train_preds)
mape_train = np.mean(np.abs((train_df['demand_gwh'] - train_preds) / train_df['demand_gwh'])) * 100
r2_train = r2_score(train_df['demand_gwh'], train_preds)

print(f"\n--- Vérification Overfitting (Train vs Test) ---")
print(f"Train -> MAE: {mae_train:.2f} GWh | MAPE: {mape_train:.2f}% | R2: {r2_train:.3f}")
print(f"Test  -> MAE: {mae_xgb:.2f} GWh | MAPE: {mape_xgb:.2f}% | R2: {r2_score(y_test, test_df['pred_xgb']):.3f}")

print("\nVérification des valeurs manquantes (NaN) dans le dataset :")
print(df.isna().sum())

# ---------------------------------------------------------
# H. Visualisation Comparative des Modèles
# ---------------------------------------------------------
plt.figure(figsize=(12, 6))
plt.plot(train_df['month'].iloc[-24:], train_df['demand_gwh'].iloc[-24:], label='Historique', color='black')
plt.plot(test_df['month'], y_test, label='Réel (2026)', color='blue', marker='o', linewidth=2)
plt.plot(test_df['month'], test_df['pred_snaive'], label=f'Seasonal Naïve ({mape_snaive:.1f}%)', color='gray', linestyle='--')
plt.plot(test_df['month'], test_df['pred_sarimax'], label=f'SARIMAX ({mape_sarimax:.1f}%)', color='green', marker='s')
plt.plot(test_df['month'], test_df['pred_xgb'], label=f'XGBoost ({mape_xgb:.1f}%)', color='orange', marker='^')
plt.plot(test_df['month'], test_df['pred_prophet'], label=f'Prophet ({mape_prophet:.1f}%)', color='purple', marker='d')

plt.title('M1 : Comparaison de Tous les Modèles (Sans Leakage)')
plt.xlabel('Mois')
plt.ylabel('Demande (GWh)')
plt.legend()
plt.grid(True, linestyle=':', alpha=0.6)
plt.tight_layout()
plt.show()