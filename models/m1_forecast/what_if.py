"""TEIP M1 recursive XGBoost simulator with CSV, JSON and PNG exports."""
import os
import sys
import json
from pathlib import Path
from datetime import datetime, timezone
import pandas as pd
import numpy as np
import xgboost as xgb
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(os.environ.get('TEIP_ROOT', str(Path(__file__).resolve().parents[2])))
INPUT = ROOT / 'data/models_input/m1/master_monthly.csv'
OUTPUT_DIR = ROOT / 'data/models_output/m1/what_if'


def get_dynamic_calendar_features(target_date):
    shares = {(2026, 2): 10/28, (2026, 3): 20/31,
              (2027, 2): 20/28, (2027, 3): 9/31}
    return shares.get((target_date.year, target_date.month), 0.0), 1.0


def save_plot(fig, name):
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / name, dpi=150)
    plt.close(fig)


def forecast_recursive(input_path, year, month):
    """Pure programmatic forecast; same XGBoost training and recursive logic."""
    if not Path(input_path).is_file():
        raise FileNotFoundError(f'Dataset introuvable : {input_path}')
    df = pd.read_csv(input_path)
    df['month'] = pd.to_datetime(df['month']).dt.to_period('M').dt.to_timestamp()
    df = df.sort_values('month').reset_index(drop=True)
    if df.month.duplicated().any() or len(pd.date_range(df.month.min(), df.month.max(), freq='MS')) != len(df):
        raise ValueError('Mois dupliqués ou manquants dans le dataset')
    if not np.isfinite(df.demand_gwh).all() or len(df) < 12:
        raise ValueError('Historique de demande invalide ou insuffisant')
    train_df = df[df.month < '2026-01'].copy()
    exclude_cols = ['month', 'demand_gwh', 'demand_gwh_per_day', 'demand_provisional']
    feature_cols = [c for c in train_df if c not in exclude_cols and pd.api.types.is_numeric_dtype(train_df[c])]
    model_xgb = xgb.XGBRegressor(n_estimators=100, max_depth=3, learning_rate=0.05,
                                subsample=0.8, colsample_bytree=0.8, random_state=42)
    model_xgb.fit(train_df[feature_cols], train_df.demand_gwh)
    target_date = pd.Timestamp(year=int(year), month=int(month), day=1)
    last_hist_date = df.month.max()
    sim_df = df.copy()
    records = []
    if target_date <= last_hist_date:
        matched = df.loc[df.month == target_date]
        if matched.empty:
            raise ValueError('Mois historique introuvable')
        base_data = matched[feature_cols].iloc[0].to_dict()
        base_prediction = float(model_xgb.predict(pd.DataFrame([base_data])[feature_cols])[0])
        records.append({'month':target_date.strftime('%Y-%m'), 'forecast_gwh':base_prediction,
                        'actual_gwh':float(matched.demand_gwh.iloc[0]), 'is_future':False})
    else:
        for next_date in pd.date_range(last_hist_date + pd.offsets.MonthBegin(1), target_date, freq='MS'):
            matched = df[(df.month.dt.month == next_date.month) & (df.month.dt.year == 2025)]
            new_row = (matched.iloc[0] if not matched.empty else sim_df.iloc[-1]).to_dict()
            new_row.update(month=next_date, year=next_date.year, month_of_year=next_date.month,
                           month_index=sim_df.month_index.iloc[-1]+1,
                           month_sin=np.sin(2*np.pi*next_date.month/12),
                           month_cos=np.cos(2*np.pi*next_date.month/12))
            ramadan, holidays = get_dynamic_calendar_features(next_date)
            new_row['ramadan_share'] = ramadan
            if 'public_holidays_weekday' in new_row:
                new_row['public_holidays_weekday'] = holidays
            if next_date.year >= 2026:
                for col in new_row:
                    if 'covid' in col:
                        new_row[col] = 0.0
            recent = sim_df.demand_gwh.tolist()
            new_row.update(demand_lag1=recent[-1], demand_lag2=recent[-2],
                           demand_lag12=recent[-12], demand_roll3=np.mean(recent[-3:]))
            base_data = {c:new_row[c] for c in feature_cols}
            base_prediction = float(model_xgb.predict(pd.DataFrame([base_data])[feature_cols])[0])
            new_row['demand_gwh'] = base_prediction
            sim_df = pd.concat([sim_df, pd.DataFrame([new_row])], ignore_index=True)
            records.append({'month':next_date.strftime('%Y-%m'), 'forecast_gwh':base_prediction,
                            'actual_gwh':None, 'is_future':True})
    run_id = datetime.now(timezone.utc).strftime('whatif_%Y%m%dT%H%M%SZ')
    forecast = pd.DataFrame(records).assign(run_id=run_id, model='XGBoost')
    return forecast, base_data, model_xgb, feature_cols, df


def run_recursive_simulation():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    target_date_str = input('Mois cible (YYYY-MM) : ').strip()
    try:
        target_date = pd.Timestamp(datetime.strptime(target_date_str, '%Y-%m'))
    except ValueError:
        raise ValueError('Format attendu : YYYY-MM')
    forecast, base_data, model_xgb, feature_cols, df = forecast_recursive(INPUT, target_date.year, target_date.month)
    base_prediction = float(forecast.forecast_gwh.iloc[-1])
    run_id = str(forecast.run_id.iloc[-1])
    month = target_date.strftime('%Y-%m')
    forecast.to_csv(OUTPUT_DIR/'recursive_forecast.csv', index=False)
    pd.DataFrame([{'month':month, **base_data}]).to_csv(OUTPUT_DIR/'baseline_features.csv', index=False)
    pd.DataFrame({'feature':feature_cols,'importance':model_xgb.feature_importances_}).sort_values('importance',ascending=False).to_csv(OUTPUT_DIR/'feature_importance.csv',index=False)
    fig, ax = plt.subplots(figsize=(12,5))
    ax.plot(df.month, df.demand_gwh,label='Historique')
    ax.plot(pd.to_datetime(forecast.month),forecast.forecast_gwh,'o-',label='XGBoost')
    ax.set(ylabel='GWh',title='Prévision récursive M1'); ax.legend(); ax.grid(alpha=.2)
    save_plot(fig,'forecast_plot.png')
    print(f'\nBaseline {month}: {base_prediction:.2f} GWh')
    for col,val in base_data.items(): print(f'  {col} = {val}')
    modified_data = base_data.copy()
    choice = input('Modifier des variables ? (oui/non) : ').strip().lower()
    if choice in ('oui','y','yes'):
        while True:
            col = input('Colonne (ou stop) : ').strip()
            if col.lower() in ('stop',''): break
            if col not in modified_data:
                print('Colonne inconnue'); continue
            try:
                val = float(input(f'Nouvelle valeur ({modified_data[col]}) : '))
                if not np.isfinite(val): raise ValueError()
                modified_data[col] = val
            except ValueError:
                print('Valeur numérique finie attendue')
    new_prediction = float(model_xgb.predict(pd.DataFrame([modified_data])[feature_cols])[0])
    gap = new_prediction-base_prediction
    changes = {c:float(modified_data[c]) for c in feature_cols if not np.isclose(modified_data[c],base_data[c],equal_nan=True)}
    result = {'run_id':run_id,'month':month,'model':'XGBoost','baseline_gwh':base_prediction,
              'scenario_gwh':new_prediction,'delta_gwh':gap,'delta_pct':100*gap/base_prediction if base_prediction else None,
              'scenario_applied':bool(changes),'changes':changes,
              'training_cutoff':'2026-01-01 (exclusive)',
              'assumptions':'2025 reference rows; recursive lags; approximate calendar limited to 2026–2027; contextual values copied; conditional response, not causal'}
    pd.DataFrame([{'month':month, **modified_data}]).to_csv(OUTPUT_DIR/'scenario_features.csv', index=False)
    pd.DataFrame([{**result,'changes':json.dumps(changes)}]).to_csv(OUTPUT_DIR/'whatif_results.csv',index=False)
    (OUTPUT_DIR/'whatif_results.json').write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')
    fig,ax=plt.subplots(figsize=(7,4)); bars=ax.bar(['Baseline','Scénario'],[base_prediction,new_prediction]); ax.bar_label(bars,fmt='%.2f'); ax.set(ylabel='GWh',title=f'What-if {month}'); save_plot(fig,'whatif_comparison.png')
    print(f'Baseline: {base_prediction:.2f} GWh | Scénario: {new_prediction:.2f} GWh | Écart: {gap:+.2f} GWh')
    print(f'[OK] Résultats : {OUTPUT_DIR}')


def main(argv=None):
    """No arguments: original interactive XGBoost. Legacy commands: old engine."""
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv == ['forecast']:
        return run_recursive_simulation()
    if argv[0] not in {'validate', 'evaluate', 'train', 'analyze', 'simulate', 'all', '-h', '--help'}:
        raise SystemExit('Expected forecast or legacy command: validate/evaluate/train/analyze/simulate/all')
    if __package__:
        from .whatif_engine.main import run
    else:
        from whatif_engine.main import run
    return run(argv)


if __name__ == '__main__':
    main()
