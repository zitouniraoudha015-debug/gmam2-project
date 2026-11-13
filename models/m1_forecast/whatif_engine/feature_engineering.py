"""Monthly weather deviations from training-window climatology; excludes target leakage."""
import numpy as np
import pandas as pd
from .config import FEATURES

RAW_MAP = {
    'temp_mean': 'temperature_anomaly',
    'cdd_18': 'cooling_anomaly',
    'hdd_18': 'heating_anomaly',
    'heatwave_days': 'heatwave_anomaly',
    'precipitation_mm': 'rain_anomaly',
}

def build_climatology(df):
    return {raw: {int(m): float(v) for m,v in df.groupby(df.month.dt.month)[raw].mean().items()}
            for raw in RAW_MAP}

def transform(df, climatology):
    d = pd.DataFrame(index=df.index)
    months = df.month.dt.month
    for m in range(1,13):
        d[f'month_{m}'] = (months == m).astype(float)
    d['time_trend'] = ((df.month.dt.year - 2020)*12 + months - 1).astype(float)/12
    for raw, feature in RAW_MAP.items():
        d[feature] = df[raw].astype(float) - months.map(climatology[raw]).astype(float)
    d['cooling_excess'] = np.maximum(d['cooling_anomaly'].to_numpy() - 35., 0.)
    d['covid_stringency'] = df['covid_stringency'].astype(float)
    return d[FEATURES]

def make_single_month(month, raw, climatology, trend_yearly=True):
    dt = pd.Timestamp(str(month)[:7] + '-01')
    r = {'month': dt}
    for name, profile in climatology.items():
        r[name] = float(profile[dt.month])
    r['covid_stringency'] = 0.0
    return pd.DataFrame([r])
