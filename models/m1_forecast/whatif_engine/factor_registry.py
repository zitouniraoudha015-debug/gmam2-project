"""Five editable weather factors; no GDP/population scenario controls."""
from .config import RAW_TO_DRIVER
UNITS = {
    'temp_mean': '°C', 'cdd_18': 'degree-days',
    'hdd_18': 'degree-days', 'heatwave_days': 'days',
    'precipitation_mm': 'mm',
}

def registry(df):
    out=[]
    for col, group in RAW_TO_DRIVER.items():
        v=df[col].dropna().astype(float)
        out.append(dict(factor=col,group=group,unit=UNITS[col],
                        observed_min=float(v.min()),observed_max=float(v.max()),
                        status='ASSOCIATIONAL_MODEL_RESPONSE',editable=True,
                        evidence_type='learned_from_monthly_data'))
    return out
