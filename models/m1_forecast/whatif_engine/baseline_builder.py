"""Historical baseline or forward month-specific climatic averages."""
import pandas as pd
from .feature_engineering import make_single_month

def baseline(df, climatology, year, month):
    if not 1 <= month <= 12: raise ValueError('month must be in [1,12]')
    dt=pd.Timestamp(year=year,month=month,day=1)
    observed=df[df.month==dt]
    if len(observed):
        row=observed.copy().reset_index(drop=True)
        row['covid_stringency']=0.
        return row,'HISTORICAL_OBSERVED_WEATHER'
    return make_single_month(dt,{},climatology),'FUTURE_MONTH_CLIMATOLOGY_NOT_WEATHER_FORECAST'
