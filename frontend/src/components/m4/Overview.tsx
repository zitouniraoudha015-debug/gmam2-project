import { BatteryCharging, Flame, Gauge, Leaf, TrendingUp, Zap } from 'lucide-react';
import { Panel, Stat } from '../UI';
import type { Provenance, RunSummary } from '../../types-m4';
import { DemandOutlookChart, MixPie } from './M4Charts';
import { DataBadge, ErrorBox, Loader, Notice, ProvenanceList, StatusPill, Table, fmt, useM4 } from './common';

interface Dashboard {
  data_status: string; provenance: Provenance[]; reference_year: number;
  reference: { technologies: { technology: string; installed_capacity_mw: number; avg_available_capacity_mw: number; generation_gwh: number }[] };
  kpis: { installed_capacity_mw: number; available_capacity_mw: number; renewable_share_generation: number | null; gas_share_generation: number | null; emissions_mt: number; emission_intensity_g_per_kwh: number | null;
    first_forecast_year: number | null; first_forecast_year_demand_gwh: number | null; first_forecast_year_peak_avg_mw: number | null; forecast_cagr_pct: number | null };
  demand: { annual_forecast: { year: number; forecast_gwh: number; lower_80: number; upper_80: number }[]; annual_actual: { year: number; actual_gwh: number }[]; model_label: string };
  benchmark: { indicator: string; unit?: string; tunisia_mean?: number | null; peer_median?: number | null; tunisia_rank?: number | null; n_countries?: number | null }[];
  data_quality: { n_errors: number; n_warnings: number; issues: { level?: string; message?: string; severity?: string }[] };
  recent_runs: RunSummary[];
  approved_reference_strategy: { name: string; version: number } | null;
}

export function Overview({ openRun }: { openRun: (id: string) => void }) {
  const q = useM4<Dashboard>('/dashboard');
  if (q.error) return <ErrorBox error={q.error} />;
  if (!q.data) return <Loader />;
  const d = q.data; const k = d.kpis;
  return (
    <div className="m4-stack">
      {d.data_status !== 'REAL' && <Notice tone="warn"><strong>Data status: {d.data_status}.</strong> Some M4 inputs (2024 reference fleet, technology costs, benchmark) are illustrative placeholders, not official Tunisian statistics. Every result is labelled with the data status of its inputs.</Notice>}
      <div className="stats-grid">
        <Stat label="Installed capacity" value={`${fmt.num(k.installed_capacity_mw)} MW`} subtitle={`${fmt.num(k.available_capacity_mw)} MW available (${d.reference_year})`} icon={BatteryCharging} />
        <Stat label="Renewables share" value={fmt.pct(k.renewable_share_generation)} subtitle="of generation, reference year" icon={Leaf} tone="blue" />
        <Stat label="Gas share" value={fmt.pct(k.gas_share_generation)} subtitle={`${fmt.num(k.emissions_mt, 2)} MtCO₂ · ${fmt.num(k.emission_intensity_g_per_kwh)} g/kWh`} icon={Flame} tone="red" />
        <Stat label={`Demand ${k.first_forecast_year ?? ''}`} value={k.first_forecast_year_demand_gwh ? `${fmt.num(k.first_forecast_year_demand_gwh / 1000, 2)} TWh` : '—'} subtitle={`avg peak ${fmt.num(k.first_forecast_year_peak_avg_mw)} MW · CAGR ${k.forecast_cagr_pct ?? '—'}%`} icon={TrendingUp} tone="purple" />
      </div>
      <div className="m4-grid-2">
        <Panel title="Demand outlook (M1)" action={<DataBadge status={d.provenance.find((p) => p.source === 'm1_demand_forecast')?.data_status} />}>
          <DemandOutlookChart actual={d.demand.annual_actual} forecast={d.demand.annual_forecast} />
          <p className="m4-note">Observed demand and M1 forecast; years after the last complete M1 year are extrapolated by M4 (and labelled so in every run).</p>
        </Panel>
        <Panel title={`Reference fleet ${d.reference_year}`} action={<DataBadge status={d.provenance.find((p) => p.source === 'reference_2024')?.data_status} />}>
          <MixPie rows={d.reference.technologies} />
          <Table head={['Technology', 'Installed MW', 'Available MW', 'Generation GWh']} rows={d.reference.technologies.map((t) => [t.technology, fmt.num(t.installed_capacity_mw), fmt.num(t.avg_available_capacity_mw), fmt.num(t.generation_gwh)])} />
        </Panel>
      </div>
      <div className="m4-grid-2">
        <Panel title="Recent runs">
          {d.recent_runs.length === 0 ? <p className="m4-note">No runs yet — open the Scenario builder to run one.</p> : (
            <Table head={['Scenario', 'Status', 'Data', '']} numericFrom={9}
              rows={d.recent_runs.map((r) => [r.scenario_name, <StatusPill status={r.status} key="s" />, <DataBadge status={r.data_status} key="d" />, <button key="o" className="m4-btn m4-btn-small" onClick={() => openRun(r.id)}>Open</button>])} />
          )}
          <p className="m4-note"><Gauge size={13} /> Planning reference: {d.approved_reference_strategy ? `${d.approved_reference_strategy.name} v${d.approved_reference_strategy.version}` : 'none approved yet'}</p>
        </Panel>
        <Panel title="Input quality">
          <p className="m4-note"><Zap size={13} /> {d.data_quality.n_errors} error(s), {d.data_quality.n_warnings} warning(s)</p>
          <ul className="m4-list">{d.data_quality.issues.map((i, n) => <li key={n}>{i.message ?? JSON.stringify(i)}</li>)}</ul>
          <ProvenanceList items={d.provenance} />
        </Panel>
      </div>
      {d.benchmark.length > 0 && (
        <Panel title="International benchmark (M3 schema)">
          <Table head={['Indicator', 'Unit', 'Tunisia', 'Peer median', 'Rank']} rows={d.benchmark.map((b) => [fmt.label(b.indicator), b.unit ?? '', fmt.num(b.tunisia_mean, 2), fmt.num(b.peer_median, 2), b.tunisia_rank ? `${b.tunisia_rank}/${b.n_countries}` : '—'])} numericFrom={2} />
        </Panel>
      )}
    </div>
  );
}
