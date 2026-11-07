import os
import pandas as pd
import numpy as np
import xgboost as xgb

def get_dynamic_calendar_features(target_date):
    """
    Fonction intelligente pour estimer ramadan_share et les jours fériés 
    pour les années futures (2026, 2027, etc.) de manière dynamique.
    """
    year = target_date.year
    month = target_date.month
    
    ramadan_share = 0.0
    public_holidays_weekday = 1.0  # Valeur moyenne habituelle
    
    # Estimation précise de Ramadan pour la Tunisie (2026 & 2027)
    if year == 2026:
        if month == 2:
            ramadan_share = 10 / 28
        elif month == 3:
            ramadan_share = 20 / 31
    elif year == 2027:
        if month == 2:
            ramadan_share = 20 / 28
        elif month == 3:
            ramadan_share = 9 / 31
            
    return ramadan_share, public_holidays_weekday

def run_recursive_simulation():
    print("\n==================================================")
    print("   ⚡ SIMULATEUR RECURSIF & PROPRE (STEG M1)     ")
    print("==================================================")
    
    # 1. Chargement du dataset
    if not os.path.exists('master_monthly_tunisia.csv'):
        print("[Erreur] Le fichier 'master_monthly_tunisia.csv' est introuvable !")
        return
        
    df = pd.read_csv('master_monthly_tunisia.csv')
    df['month'] = pd.to_datetime(df['month'])
    df = df.sort_values('month').reset_index(drop=True)
    
    # Découpage train
    train_df = df[df['month'] < '2026-01'].copy()
    
    # Préparation des features
    exclude_cols = ['month', 'demand_gwh', 'demand_gwh_per_day', 'demand_provisional']
    feature_cols = [col for col in train_df.columns if col not in exclude_cols and pd.api.types.is_numeric_dtype(train_df[col])]
    
    # Entraînement du modèle XGBoost
    model_xgb = xgb.XGBRegressor(
        n_estimators=100, max_depth=3, learning_rate=0.05,
        subsample=0.8, colsample_bytree=0.8, random_state=42
    )
    model_xgb.fit(train_df[feature_cols], train_df['demand_gwh'])
    
    print(f"\n[OK] Modèle entraîné avec succès.")
    print(f"Dernier mois historique dans la base : {df['month'].max().strftime('%Y-%m')}")
    
    # 2. Demander jusqu'où l'utilisateur veut faire la prévision récursive
    target_date_str = input("\nEntrez le mois cible futur (Format YYYY-MM, ex: 2027-07) : ").strip()
    
    try:
        target_date = pd.to_datetime(target_date_str + '-01')
    except Exception:
        print("[Erreur] Format de date invalide. Utilisation par défaut de 2027-07.")
        target_date = pd.to_datetime('2027-07-01')
        
    last_hist_date = df['month'].max()
    
    if target_date <= last_hist_date:
        print("[Attention] La date est déjà dans le passé ou présente.")
        row_idx = df[df['month'] == target_date].index
        if len(row_idx) > 0:
            base_data = df[feature_cols].iloc[row_idx[0]].to_dict()
        else:
            base_data = df[feature_cols].iloc[-1].to_dict()
        base_prediction = model_xgb.predict(pd.DataFrame([base_data])[feature_cols])[0]
    else:
        # --- BOUCLE RECURSIVE INTELLIGENTE ---
        print(f"\n--- Lancement de la simulation récursive jusqu'à {target_date.strftime('%Y-%m')} ---")
        
        sim_df = df.copy()
        current_date = last_hist_date
        
        while current_date < target_date:
            next_date = current_date + pd.DateOffset(months=1)
            target_month_of_year = next_date.month
            
            # Récupération saisonnière (Météo du même mois en 2025)
            matching_historical_rows = df[(df['month'].dt.month == target_month_of_year) & (df['month'].dt.year == 2025)]
            
            if not matching_historical_rows.empty:
                base_ref_row = matching_historical_rows.iloc[0].copy()
            else:
                base_ref_row = sim_df.iloc[-1].copy()
                
            new_row = base_ref_row.to_dict()
            
            # Mettre à jour les informations temporelles
            new_row['month'] = next_date
            new_row['year'] = next_date.year
            new_row['month_of_year'] = next_date.month
            
            last_index = sim_df['month_index'].iloc[-1]
            new_row['month_index'] = last_index + 1
            
            new_row['month_sin'] = np.sin(2 * np.pi * next_date.month / 12)
            new_row['month_cos'] = np.cos(2 * np.pi * next_date.month / 12)
            
            # MISE A JOUR AUTOMATIQUE DE RAMADAN
            dyn_ramadan, dyn_holidays = get_dynamic_calendar_features(next_date)
            new_row['ramadan_share'] = dyn_ramadan
            if 'public_holidays_weekday' in new_row:
                new_row['public_holidays_weekday'] = dyn_holidays
            
            # TÉLÉ-NETTOYAGE COVID POUR LES ANNÉES FUTURES (2026+)
            if next_date.year >= 2026:
                for col in new_row:
                    if 'covid' in col:
                        new_row[col] = 0.0
            
            # Gestion des Lags de manière récursive
            recent_demands = sim_df['demand_gwh'].tolist()
            new_row['demand_lag1'] = recent_demands[-1]
            new_row['demand_lag2'] = recent_demands[-2] if len(recent_demands) >= 2 else recent_demands[-1]
            new_row['demand_lag12'] = recent_demands[-12] if len(recent_demands) >= 12 else recent_demands[0]
            new_row['demand_roll3'] = np.mean(recent_demands[-3:])
            
            # Prédiction
            X_pred = pd.DataFrame([new_row])[feature_cols]
            pred_val = model_xgb.predict(X_pred)[0]
            new_row['demand_gwh'] = pred_val
            
            sim_df = pd.concat([sim_df, pd.DataFrame([new_row])], ignore_index=True)
            current_date = next_date
            
        base_data = sim_df[sim_df['month'] == target_date][feature_cols].iloc[0].to_dict()
        base_prediction = sim_df[sim_df['month'] == target_date]['demand_gwh'].iloc[0]

    print(f"\n--------------------------------------------------")
    print(f"🎯 PRÉDICTION (Baseline Propre) pour {target_date.strftime('%Y-%m')} : {base_prediction:.2f} GWh")
    print(f"--------------------------------------------------")
    
    # Affichage des valeurs de base
    print(f"\n📊 Valeurs actuelles pour {target_date.strftime('%Y-%m')} (Covid nettoyé à 0) :")
    print("--------------------------------------------------")
    for col, val in base_data.items():
        print(f"   * {col} = {val}")
    print("--------------------------------------------------")
    
    # 3. What-If (Modification interactive)
    choix_whatif = input("\nEst-ce que vous voulez modifier des variables pour un What-If sur ce mois ? (oui/non) : ").strip().lower()
    
    if choix_whatif in ['oui', 'y', 'yes']:
        print("\n--- Étape : Modification des valeurs (What-If) ---")
        print("Entrez le nom de la colonne à modifier (ou 'stop' pour finir).")
        
        modified_data = base_data.copy()
        
        while True:
            col = input("  -> Nom de la colonne à modifier (ou 'stop' pour finir) : ").strip()
            if col.lower() == 'stop' or col == '':
                break
            if col in modified_data:
                try:
                    val = float(input(f"     Nouvelle valeur pour '{col}' (actuelle: {modified_data[col]}) : "))
                    modified_data[col] = val
                    print(f"     [OK] {col} mis à jour à {val}")
                except ValueError:
                    print("     [Erreur] Veuillez entrer un nombre valide.")
            else:
                print(f"     [Attention] La colonne '{col}' n'existe pas !")
                
        new_input_df = pd.DataFrame([modified_data])[feature_cols]
        new_prediction = model_xgb.predict(new_input_df)[0]
        
        gap = new_prediction - base_prediction
        gap_pct = (gap / base_prediction) * 100 if base_prediction != 0 else 0
        
        print("\n--------------------------------------------------")
        print(f"🔮 RÉSULTAT APRÈS MODIFICATION (WHAT-IF) :")
        print(f"   Consommation initiale : {base_prediction:.2f} GWh")
        print(f"   Consommation simulée  : {new_prediction:.2f} GWh")
        print(f"   Écart                 : {gap:+.2f} GWh ({gap_pct:+.2f} %)")
        print("--------------------------------------------------")
    else:
        print("\n[OK] Fin de la simulation.")

if __name__ == "__main__":
    run_recursive_simulation()