import { useEffect, useState } from 'react';
import { BarChart3, Play, RefreshCw, TrendingUp, Zap } from 'lucide-react';
import { DemandChart } from '../components/Charts';
import { ErrorState, Loading, PageHeading, Panel, Stat } from '../components/UI';
import { api, post } from '../lib/api';
import type { MonthlyPoint } from '../types';

type ForecastData = {
  demo: boolean; status?: string; run_id?: string | null; last_observed_month: string;
  target_month?: string | null; target_forecast_gwh?: number; horizon?: number;
  interval_note?: string; points: MonthlyPoint[];
};
type Factor = { factor: string; group: string; unit: string; observed_min: number; observed_max: number;
  status: string; evidence_type: string };
type WhatIfResult = {
  run_id: string; forecast_run_id: string; target_month: string; status: string;
  forecast_baseline_gwh: number; whatif_model_baseline_gwh: number;
  scenario_forecast_gwh: number; delta_gwh: number; delta_pct_vs_forecast: number;
  warnings: string[]; points: MonthlyPoint[]; contributions: { factor: string; delta_gwh: number; method: string }[];
};
const names: Record<string, string> = {
  temp_mean: 'Average temperature', cdd_18: 'Cooling degree days (>18°C)',
  hdd_18: 'Heating degree days (<18°C)', heatwave_days: 'Heatwave days',
  precipitation_mm: 'Rainfall',
};
const defaultDate = () => ({ year: 2027, month: 8 });

export function ForecastPage() {
  const [date, setDate] = useState(defaultDate);
  const [forecast, setForecast] = useState<ForecastData | null>(null);
  const [factorList, setFactorList] = useState<Factor[]>([]);
  const [values, setValues] = useState<Record<string, string>>({});
  const [baselineValues, setBaselineValues] = useState<Record<string, number>>({});
  const [selected, setSelected] = useState<Record<string, boolean>>({});
  const [scenario, setScenario] = useState<WhatIfResult | null>(null);
  const [pending, setPending] = useState<'forecast' | 'scenario' | null>(null);
  const [starting, setStarting] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    Promise.all([api<ForecastData>('/forecast'), api<{ factors: Factor[] }>('/whatif/factors')])
      .then(([f, factors]) => {
        setForecast(f);
        setFactorList(factors.factors);
        setValues(Object.fromEntries(factors.factors.map((x) => [x.factor, String(Number(((x.observed_min + x.observed_max) / 2).toFixed(3)))])));
      })
      .catch((e) => setError(e instanceof Error ? e.message : String(e)))
      .finally(() => setStarting(false));
  }, []);

  useEffect(() => {
    api<{ values: Record<string, number> }>(`/whatif/baseline?year=${date.year}&month=${date.month}`)
      .then((response) => {
        setBaselineValues(response.values);
        setValues(Object.fromEntries(Object.entries(response.values).map(([key,value]) => [key, key === 'heatwave_days' ? String(Math.round(value)) : String(Number(value.toFixed(3)))])));
      })
      .catch(() => { /* main forecast action will surface invalid date errors */ });
  }, [date.year, date.month]);

  async function predict() {
    setError(''); setScenario(null); setPending('forecast');
    try {
      const result = await post<ForecastData>('/forecast/run', date);
      setForecast(result);
    } catch (e) { setError(e instanceof Error ? e.message : String(e)); }
    finally { setPending(null); }
  }

  async function simulate() {
    setError(''); setPending('scenario');
    try {
      const changes = Object.fromEntries(factorList.filter((f) => selected[f.factor])
        .map((f) => [f.factor, Number(values[f.factor])]));
      if (!Object.keys(changes).length) throw new Error('Select at least one factor to change.');
      if (Object.values(changes).some((value) => !Number.isFinite(value))) throw new Error('A selected value is invalid.');
      const result = await post<WhatIfResult>('/whatif', { ...date, changes });
      setScenario(result);
      setForecast((previous) => previous ? { ...previous, target_month: result.target_month, points: result.points,
        target_forecast_gwh: result.forecast_baseline_gwh, run_id: result.forecast_run_id, status: 'SUCCEEDED' } : previous);
    } catch (e) { setError(e instanceof Error ? e.message : String(e)); }
    finally { setPending(null); }
  }

  if (starting) return <Loading />;
  if (!forecast) return <ErrorState error={new Error(error || 'Could not load actual M1 history')} />;
  const forecastMonths = forecast.points.filter((x) => x.is_forecast === true || x.is_forecast === 'True' || x.is_forecast === 'true');
  const last = forecast.last_observed_month;
  const observed = forecast.points.filter((p) => p.demand_gwh !== null && p.demand_gwh !== undefined && p.demand_gwh !== '');
  const latest = observed[observed.length - 1];

  return <>
    <PageHeading title="M1 - Tunisia Electricity Demand" description="Historical measurements, on-demand Ensemble v2 forecasts, and What-If scenarios with five weather factors." />
    <div className="stats-grid">
      <Stat label="Last observed month" value={last} subtitle="From master_monthly.csv" icon={Zap} />
      <Stat label="Last observed demand" value={latest ? `${Number(latest.demand_gwh).toFixed(0)} GWh` : '-'} subtitle="Actual dataset; may include provisional readings" icon={TrendingUp} />
      <Stat label="Forecast target" value={forecast.target_month || 'Pending'} subtitle={forecast.run_id ? `Run ${forecast.run_id}` : 'Select a target month'} icon={BarChart3} tone="blue" />
      <Stat label="Target forecast" value={forecast.target_forecast_gwh !== undefined ? `${forecast.target_forecast_gwh.toFixed(0)} GWh` : '-'} subtitle="Ensemble v2 model prediction" icon={TrendingUp} />
    </div>
    <div className="forecast-layout">
      <Panel title="Observed demand and dynamic forecast" className="forecast-chart">
        <DemandChart points={forecast.points} height={340} />
        <p className="muted">{observed.length} historical months, {forecastMonths.length} forecast months. Values in the chart are TWh; model outputs are saved in GWh.</p>
        {forecast.interval_note && <p className="muted">{forecast.interval_note}</p>}
      </Panel>
      <Panel title="Generate forecast">
        <label>Target year
          <input type="number" min={2026} max={2100} value={date.year} onChange={e => setDate({ ...date, year: Number(e.target.value) })} />
        </label>
        <label>Target month
          <select value={date.month} onChange={e => setDate({ ...date, month: Number(e.target.value) })}>
            {['January','February','March','April','May','June','July','August','September','October','November','December'].map((name,i) => <option key={name} value={i+1}>{name}</option>)}
          </select>
        </label>
        <button className="primary-button full" disabled={pending !== null} onClick={predict}>
          <Play size={17}/>{pending === 'forecast' ? 'Running Ensemble v2...' : 'Predict to selected month'}
        </button>
        <p className="muted">Forecasts each intervening month from {last} to the selected target (maximum 60 months). Each click runs the actual M1 model and saves CSV results.</p>
        {forecast.run_id && <p className="muted">Last run: {forecast.run_id}</p>}
      </Panel>
    </div>
    <div className="forecast-layout">
      <Panel title="What-If Engine - five weather factors">
        <p className="muted">Select a factor and enter its new absolute value. Leave other factors unchanged. Weather responses are learned from historical monthly data. These are conditional model associations, not causal effects.</p>
        {factorList.map((factor) => <div key={factor.factor} className="teip-factor-row">
          <label className="teip-factor-check">
            <input type="checkbox" checked={!!selected[factor.factor]} onChange={e => setSelected({ ...selected, [factor.factor]: e.target.checked })}/>
            {names[factor.factor] || factor.factor} <small>({factor.unit})</small>
          </label>
          {baselineValues[factor.factor] !== undefined && <small>Reference: {Number(baselineValues[factor.factor].toFixed(2))}</small>}
          <input type="number" step={factor.factor === 'heatwave_days' ? '1' : 'any'}
            disabled={!selected[factor.factor]} value={values[factor.factor] ?? ''}
            onChange={e => setValues({ ...values, [factor.factor]: e.target.value })}/>
        </div>)}
        <button className="primary-button full" disabled={pending !== null} onClick={simulate}>
          <RefreshCw size={17}/>{pending === 'scenario' ? 'Running What-If…' : 'Simulate selected factors'}
        </button>
        <p className="muted">The weather-response delta is added to the Ensemble v2 target forecast. This is an exploratory hybrid scenario, not a causal prediction.</p>
      </Panel>
      <Panel title="What-If results">
        {scenario ? <>
          <div className="stats-grid whatif-stats-grid"><div><strong>Baseline Ensemble v2</strong><p>{scenario.forecast_baseline_gwh.toFixed(1)} GWh</p></div>
          <div><strong>Scenario forecast</strong><p>{scenario.scenario_forecast_gwh.toFixed(1)} GWh</p></div>
          <div><strong>Demand change</strong><p>{scenario.delta_gwh >= 0 ? '+' : ''}{scenario.delta_gwh.toFixed(1)} GWh</p></div>
          <div><strong>Change (%)</strong><p>{scenario.delta_pct_vs_forecast.toFixed(2)}%</p></div></div>
          <p className="muted">Separate response-model baseline: {scenario.whatif_model_baseline_gwh.toFixed(1)} GWh.</p>
          <div className="table-scroll"><table><thead><tr><th>Factor</th><th>Attributed change (GWh)</th><th>Method</th></tr></thead>
          <tbody>{scenario.contributions.map((r) => <tr key={r.factor}><td>{names[r.factor] || r.factor}</td><td>{r.delta_gwh.toFixed(2)}</td><td>{r.method}</td></tr>)}</tbody></table></div>
          {scenario.warnings.map((w,i) => <p key={i} className="muted">• {w}</p>)}
        </> : <p className="muted">Choose your month and variables, then simulate. The chart will add a scenario marker on the selected target month.</p>}
      </Panel>
    </div>
    {error && <p className="form-error" role="alert">{error}</p>}
  </>;
}


