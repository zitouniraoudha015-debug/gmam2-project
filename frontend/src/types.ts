/** API DTOs. Numerical CSV values are serialized as strings by FastAPI. */
export interface MonthlyPoint {
  month: string;
  demand_gwh: string;
  forecast_gwh: string;
  lower_80: string;
  upper_80: string;
  lower_95: string;
  upper_95: string;
  is_forecast: string | boolean;
}

export interface Anomaly {
  month: string;
  residual_gwh: string;
  z_robust: string;
  n_detectors: string;
  severity: string;
  anomaly_type: string;
  review_status: string;
  note: string;
}

export interface Country {
  country: string;
  iso3: string;
  demand_per_capita_mwh: string;
  co2_intensity_t_mwh: string;
  renewable_share_pct: string;
  structural_distance: string;
  reference_status: string;
}

export interface MixPart {
  technology: string;
  share_pct: string;
}

export interface EnergyBalance {
  year: string;
  production_twh: string;
  imports_twh: string;
  demand_twh: string;
  exports_twh: string;
  losses_twh: string;
  residual_twh: string;
}

export interface ForecastMetric {
  horizon: string;
  mae_gwh: string;
  rmse_gwh: string;
  mape_pct: string;
  mase: string;
}

export interface Scenario {
  name: string;
  co2_reduction_pct: string;
  cost_billion: string;
  import_dependency_pct: string;
  renewable_share_pct: string;
  feasibility: string;
}

export interface DashboardResponse {
  demo: boolean;
  country: string;
  year: number;
  kpis: {
    annual_demand_twh: number | null;
    anomaly_count: number;
    balance_residual_pct: number | null;
    renewable_share_pct: number | null;
  };
  demand: MonthlyPoint[];
  mix: MixPart[];
  balance: EnergyBalance;
  countries: Country[];
  scenarios: Scenario[];
}

export interface Run {
  run_id: string;
  model: string;
  status: string;
  dataset_version: string;
  model_version: string;
  created_at: string;
  message: string;
}

export const numeric = (value: string | number | null | undefined): number =>
  value === undefined || value === null || value === '' ? NaN : Number(value);
