"""
Climate data acquisition package (NASA POWER, Open-Meteo, optional
ERA5/NOAA GHCN).

Purpose: fetch historical climate variables for Tunisia via the shared
fetch layer (src/fetch) according to configs/sources.yaml entries.
Inputs: date range, geographic coverage, enabled source list (from config).
Outputs: raw snapshots under data/raw/climate/, to be cleaned into
data/processed/numerical/monthly_energy_factors.csv downstream.

Status: NOT IMPLEMENTED.
"""
