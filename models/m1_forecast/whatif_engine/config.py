"""M1 v4 five-control weather scenario model; no fixed factor weights."""
from pathlib import Path
import os
ROOT = Path(os.environ.get('TEIP_ROOT', r'C:\Users\Adam\Desktop\TEIP'))
INPUT = ROOT / 'data' / 'models_input' / 'm1' / 'master_monthly.csv'
OUTPUT = ROOT / 'data' / 'models_output' / 'm1'
VERSION = 'm1-whatif-v6.0'
GROUPS = {
    'temperature': ['temperature_anomaly'],
    'cooling': ['cooling_anomaly', 'cooling_excess'],
    'heating': ['heating_anomaly'],
    'heatwaves': ['heatwave_anomaly'],
    'rainfall': ['rain_anomaly'],
}
DRIVERS = [c for cols in GROUPS.values() for c in cols]
FEATURES = [f'month_{i}' for i in range(1,13)] + ['time_trend'] + DRIVERS + ['covid_stringency']
RAW_TO_DRIVER = {
    'temp_mean': 'temperature',
    'cdd_18': 'cooling',
    'hdd_18': 'heating',
    'heatwave_days': 'heatwaves',
    'precipitation_mm': 'rainfall',
}
ECONOMIC = []
SCENARIO_FACTORS = list(RAW_TO_DRIVER)
MIN_MONTHS = 48
