"""Feature engineering for Tunisia electricity. Usage: build_features.py <data_root> <dhia_out_root> <wb_root> <out_dir>"""
import sys, calendar, numpy as np, pandas as pd
R, OM, WB, OUT = sys.argv[1:5]
clean = f"{R}/sarra/teip-data/data/clean/"

# ---------------------------------------------------------------- MONTHLY
e = pd.read_csv(clean + "energy_tunisia.csv", low_memory=False)
em = e[e.frequency == "monthly"].pivot_table(index="period", columns="indicator", values="value")
em = em.rename(columns={"electricity_demand": "demand_gwh", "electricity_generation": "generation_gwh",
                        "electricity_net_imports": "net_imports_gwh", "power_co2_intensity": "co2_intensity_g_kwh",
                        "power_sector_emissions": "power_emissions_mt"})
x = pd.read_csv(clean + "electricity_mix.csv", low_memory=False)
gm = x[(x.frequency == "monthly") & (x.indicator == "electricity_generation")].pivot_table(
    index="period", columns="technology", values="value").add_prefix("gen_gwh_")
# --- robustness: the team files evolve, so check what we need and say clearly what is missing
for col in ["demand_gwh", "generation_gwh"]:
    if col not in em:
        sys.exit(f"ERROR: monthly indicator for {col} not found in energy_tunisia.csv. Available: {list(em.columns)}")
if "net_imports_gwh" not in em:
    print("WARNING: no monthly net-imports indicator in energy_tunisia.csv; using demand - generation instead")
    em["net_imports_gwh"] = em.demand_gwh - em.generation_gwh
for col in ["co2_intensity_g_kwh", "power_emissions_mt"]:
    if col not in em:
        print(f"WARNING: {col} is missing in energy_tunisia.csv; filled with NaN"); em[col] = np.nan
for t_ in ["gas", "hydro", "solar", "wind"]:
    if f"gen_gwh_{t_}" not in gm:
        print(f"WARNING: no monthly generation for technology '{t_}' in electricity_mix.csv; filled with NaN"); gm[f"gen_gwh_{t_}"] = np.nan
df = em.join(gm).reset_index().rename(columns={"period": "month"})
df["month"] = pd.PeriodIndex(df["month"], freq="M")
df = df.sort_values("month").reset_index(drop=True)

# weather: daily, 24 governorates -> national daily mean (simple average, NOT population-weighted)
w = pd.read_csv(clean + "weather_tunisia.csv")
w["date"] = pd.to_datetime(w.timestamp)
nat = w.pivot_table(index="date", columns="parameter", values="value", aggfunc="mean")
nat["month"] = nat.index.to_period("M")
nat["cdd24"] = (nat.temperature_mean - 24).clip(lower=0)
nat["hdd18"] = (18 - nat.temperature_mean).clip(lower=0)
nat["hot_day35"] = (nat.temperature_max >= 35).astype(int)
base = nat[nat.index.year <= 2019]
clim = base.groupby(base.index.month).temperature_max.mean()       # 2009-2019 climatology by calendar month
wm = nat.groupby("month").agg(t_mean=("temperature_mean", "mean"), t_max_mean=("temperature_max", "mean"),
                              t_max_peak=("temperature_max", "max"), precip_mm=("precipitation_total", "sum"),
                              cdd24=("cdd24", "sum"), hdd18=("hdd18", "sum"), hot_days35=("hot_day35", "sum"),
                              n_days=("temperature_mean", "count")).reset_index()
wm["tmax_anomaly"] = wm.t_max_mean - wm.month.dt.month.map(clim)
df = df.merge(wm, on="month", how="left")

# calendar (Open-Meteo master): ramadan, holidays, weekends
o = pd.read_csv(f"{OM}/openmeteo/master/observations.csv")
cal = o[o.domain == "calendar"].pivot_table(index="period_label", columns="indicator_id", values="value").reset_index()
cal["month"] = pd.PeriodIndex(cal.period_label, freq="M"); cal = cal.drop(columns="period_label")
df = df.merge(cal, on="month", how="left")

# engineered features
df["days_in_month"] = df.month.dt.days_in_month
df["working_days"] = (df.days_in_month - df.weekend_days - df.holiday_days).clip(lower=0)
df["demand_per_day_gwh"] = df.demand_gwh / df.days_in_month           # removes the 28-31 day effect
df["m"] = df.month.dt.month
df["sin_m"] = np.sin(2 * np.pi * df.m / 12); df["cos_m"] = np.cos(2 * np.pi * df.m / 12)
df["t_index"] = np.arange(len(df))
df["is_summer"] = df.m.isin([6, 7, 8, 9]).astype(int)
df["demand_lag1"] = df.demand_per_day_gwh.shift(1)
df["demand_lag12"] = df.demand_per_day_gwh.shift(12)
df["demand_roll3"] = df.demand_per_day_gwh.rolling(3).mean()
df["demand_yoy_pct"] = (df.demand_per_day_gwh / df.demand_lag12 - 1) * 100
cnt = df.groupby(df.month.dt.year).demand_per_day_gwh.transform("count")
yr = df.groupby(df.month.dt.year).demand_per_day_gwh.transform("mean").where(cnt == 12)   # complete years only
df["seasonal_index"] = df.demand_per_day_gwh / yr                      # 1.00 = year average (NaN in partial years)
df["cdd24_x_working"] = df.cdd24 * df.working_days / df.days_in_month
df["cdd24_x_ramadan"] = df.cdd24 * (df.ramadan_days > 0)
tot = df.generation_gwh
df["gas_share_pct"] = df.gen_gwh_gas / tot * 100
df["solar_share_pct"] = df.gen_gwh_solar / tot * 100
df["wind_share_pct"] = df.gen_gwh_wind / tot * 100
df["renewable_share_pct"] = (df.gen_gwh_solar + df.gen_gwh_wind + df.gen_gwh_hydro) / tot * 100
df["net_import_share_pct"] = df.net_imports_gwh / df.demand_gwh * 100
df["balance_gap_gwh"] = df.demand_gwh - (df.generation_gwh + df.net_imports_gwh)   # should be ~0
df["month"] = df.month.astype(str)
df.to_csv(f"{OUT}/features_monthly.csv", index=False)

# ---------------------------------------------------------------- ANNUAL
pk = pd.read_csv(f"{R}/kabil/dataset_clean/datasets/electricity/electricity_peak_demand.csv")
pk["y"] = pd.to_numeric(pk.year, errors="coerce")
pk = pk[pk.y.notna() & pk.criteria.str.contains("Peak Power|Puissance maximale|Pointe électricité", case=False, regex=True)
        & ~pk.criteria.str.contains("secondary|trough", case=False)]
a = pk.groupby("y").value.max().rename("peak_mw").rename_axis("year").reset_index(); a["year"] = a.year.astype(int)
ea = e[(e.frequency == "annual") & (e.indicator == "electricity_generation") & (e.sector == "power")] if (e.sector == "power").any() else e[(e.frequency == "annual") & (e.indicator == "electricity_generation")]
ea = ea.assign(year=pd.to_numeric(ea.period, errors="coerce")).groupby("year").value.first().rename("generation_gwh").reset_index()
a = a.merge(ea, on="year", how="left")
for ind, nm in [("electricity_demand", "demand_gwh"), ("power_co2_intensity", "co2_intensity_g_kwh")]:
    t = e[(e.frequency == "annual") & (e.indicator == ind)]; t = t.assign(year=pd.to_numeric(t.period, errors="coerce")).groupby("year").value.first().rename(nm).reset_index()
    a = a.merge(t, on="year", how="left")
xa = x[(x.frequency == "annual") & (x.indicator == "electricity_generation")].assign(year=lambda d: pd.to_numeric(d.period, errors="coerce"))
sh = xa.pivot_table(index="year", columns="technology", values="value")
sh["ren"] = sh[[c for c in ["hydro", "solar", "wind", "bioenergy", "other_renewables"] if c in sh]].sum(axis=1)
a = a.merge((sh.gas / sh.sum(axis=1) * 100).rename("gas_share_pct").reset_index(), on="year", how="left")
a = a.merge((sh.ren / sh.drop(columns="ren").sum(axis=1) * 100).rename("renewable_share_pct").reset_index(), on="year", how="left")
wb = pd.read_csv(f"{WB}/worldbank/master/observations.csv")
for ind, nm in [("gdp_constant_2015_usd", "gdp_const_usd"), ("population", "population")]:
    t = wb[wb.indicator_id == ind][["year", "value"]].rename(columns={"value": nm}); a = a.merge(t, on="year", how="left")
a = a.sort_values("year").reset_index(drop=True)
a["load_factor_pct"] = a.generation_gwh * 1000 / (a.peak_mw * 8760) * 100
a["peak_to_avg_ratio"] = 100 / a.load_factor_pct
a["gen_per_capita_kwh"] = a.generation_gwh * 1e6 / a.population
a["gdp_per_capita_usd"] = a.gdp_const_usd / a.population
a["elec_intensity_kwh_per_usd"] = a.generation_gwh * 1e6 / a.gdp_const_usd
for c in ["peak_mw", "generation_gwh", "gdp_const_usd", "population"]:
    a[f"{c}_yoy_pct"] = a[c].pct_change() * 100
a["gen_cagr5_pct"] = ((a.generation_gwh / a.generation_gwh.shift(5)) ** (1 / 5) - 1) * 100
a["gdp_cagr5_pct"] = ((a.gdp_const_usd / a.gdp_const_usd.shift(5)) ** (1 / 5) - 1) * 100
# elasticity: slope of ln(generation) on ln(GDP) over a rolling 10-year window (ratio of 5y growth rates was unstable)
lg, ly = np.log(a.generation_gwh.values), np.log(a.gdp_const_usd.values)
a["elasticity_10y"] = [np.polyfit(ly[i-9:i+1], lg[i-9:i+1], 1)[0] if i >= 9 else np.nan for i in range(len(a))]
a.to_csv(f"{OUT}/features_annual.csv", index=False)
print("monthly", df.shape, "| annual", a.shape)
