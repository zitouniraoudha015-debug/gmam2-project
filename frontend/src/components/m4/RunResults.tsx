import { CheckCircle2, XCircle } from 'lucide-react';
import { Panel } from '../UI';
import type { OperationalMonth, RunDetail, RunResult, Summary } from '../../types-m4';
import { CapacityChart, EmissionsCostChart, GenerationChart, OperationalChart, ParetoChart, SharesChart } from './M4Charts';
import { DataBadge, Empty, fmt, Metric, Notice, ProvenanceList, StatusPill, Table } from './common';

const techList = (m: Record<string, number> | undefined) =>
  m ? Object.entries(m).filter(([, v]) => v > 0).map(([k, v]) => `${k} ${fmt.num(v)} MW`).join(' · ') || 'none' : '—';

export function SummaryMetrics({ s }: { s: Summary }) {
  return (
    <div className="m4-metrics">
      <Metric label="Total cost (NPV)" value={`${fmt.num(s.total_cost_npv_musd)} MUSD`} hint="discounted to 2024" />
      <Metric label="Investment" value={`${fmt.num(s.total_investment_musd)} MUSD`} />
      <Metric label="Emissions (horizon)" value={`${fmt.num(s.total_emissions_mt, 1)} Mt`} hint={s.emission_change_vs_2024_pct !== null ? `${fmt.num(s.emission_change_vs_2024_pct, 1)}% in ${s.final_year} vs 2024` : undefined} />
      <Metric label={`Renewables ${s.final_year}`} value={fmt.pct(s.renewable_share_final_year)} />
      <Metric label={`Gas share ${s.final_year}`} value={fmt.pct(s.gas_share_final_year)} />
      <Metric label="Energy dependence" value={fmt.pct(s.dependence_share_horizon)} hint="horizon average" />
      <Metric label="Min. reserve margin" value={fmt.pct(s.min_reserve_margin)} />
      <Metric label="Unserved energy" value={`${fmt.num(s.total_unserved_gwh, 1)} GWh`} />
    </div>
  );
}

function Validation({ r }: { r: RunResult }) {
  const v = r.validation;
  if (!v) return null;
  return (
    <Panel title={`Independent validation — ${v.status}`}>
      <div className="m4-checks">
        {v.physical_checks.map((c) => (
          <span key={c.check} className={c.passed ? 'ok' : 'bad'}>{c.passed ? <CheckCircle2 size={13} /> : <XCircle size={13} />} {fmt.label(c.check)}</span>
        ))}
      </div>
      <Table head={['Constraint', 'Scope', 'Value', 'Limit', 'Met']} rows={v.constraints.slice(0, 80).map((c) => [
        fmt.label(c.constraint), c.scope, `${fmt.num(c.value, 3)} ${c.unit}`, `${c.relation} ${fmt.num(c.limit, 3)}`,
        c.satisfied ? <CheckCircle2 size={14} className="m4-ok" key="ok" /> : <XCircle size={14} className="m4-bad" key="no" />])} numericFrom={2} />
      {v.simulation_check && <p className="m4-note">Cross-check by merit-order simulation: {v.simulation_check.adequate ? 'supply adequate' : 'adequacy issues'} (unserved {fmt.num(v.simulation_check.unserved_gwh, 2)} GWh).</p>}
    </Panel>
  );
}

function OperationalView({ months }: { months: OperationalMonth[] }) {
  return (
    <>
      <Panel title="Operating plan — generation by month"><OperationalChart months={months} /></Panel>
      <Panel title="Monthly operation">
        <Table head={['Period', 'Demand GWh', 'Gas GWh', 'Imports GWh', 'Unserved GWh', 'Units in service', 'Reserve', 'Cost MUSD']}
          rows={months.map((m) => [m.period, fmt.num(m.demand_gwh), fmt.num(m.gas_gwh), fmt.num(m.imports_gwh), fmt.num(m.unserved_gwh, 2),
            Object.entries(m.units_in_service).map(([k, v]) => `${k} ${v}/${m.units_available[k] ?? '?'}`).join(', '), fmt.pct(m.reserve_margin_achieved), fmt.num(m.operating_cost_musd, 1)])} />
      </Panel>
    </>
  );
}

/** Full detail of one stored run: optimization, simulation, Pareto or operational. */
export function RunView({ run }: { run: RunDetail }) {
  const r = run.result;
  const res = r.results;
  const annual = res?.annual ?? [];
  const months = (r as unknown as { results?: { monthly?: OperationalMonth[] } }).results?.monthly;
  const operational = run.kind === 'operational';
  return (
    <div className="m4-stack">
      <Panel title={`${run.scenario_name} — ${fmt.label(run.kind)}`} action={<span className="m4-row"><StatusPill status={run.status} /><DataBadge status={run.data_status} /></span>}>
        <p className="m4-note">{run.method.replaceAll('_', ' ')} · {fmt.date(run.created_at)} · {run.duration_seconds}s · run {run.id}</p>
        {r.message && <Notice tone={run.feasible ? 'ok' : 'warn'}>{r.message}</Notice>}
        {!run.feasible && r.diagnostics && (
          <Notice tone="warn">
            <strong>Infeasibility diagnosis:</strong> {r.diagnostics.summary}
            <ul>{r.diagnostics.violations.map((v, i) => <li key={i}>{v.title}{v.years.length ? ` (${v.years[0]}–${v.years[v.years.length - 1]})` : ''}: {fmt.num(v.total_shortfall, 1)} {v.unit}</li>)}</ul>
            No plan is reported because none satisfies every constraint. Relax a constraint, shorten the horizon or provide a larger reference system.
          </Notice>
        )}
        {run.summary && !operational && <SummaryMetrics s={run.summary as Summary} />}
      </Panel>

      {run.kind === 'pareto' && r.points && (
        <Panel title={`Pareto frontier — ${fmt.label(r.primary ?? '')} vs ${fmt.label(r.secondary ?? '')}`}>
          <ParetoChart points={r.points} primary={r.primary ?? 'min_cost'} secondary={r.secondary ?? 'min_emissions'} />
          <Table head={['ε', 'Status', 'Cost NPV (MUSD)', 'Emissions (Mt)', 'RE share final']} rows={r.points.map((p) => [fmt.num(p.epsilon, 3), <StatusPill status={p.status} key="s" />,
            fmt.num(p.objective_values?.min_cost), fmt.num(p.objective_values?.min_emissions, 2), fmt.pct(p.renewable_share_final_year)])} />
        </Panel>
      )}

      {!operational && annual.length > 0 && (
        <>
          <div className="m4-grid-2">
            <Panel title="Electricity supply (GWh)"><GenerationChart annual={annual} /></Panel>
            <Panel title="Installed capacity (MW)"><CapacityChart annual={annual} /></Panel>
            <Panel title="Shares of supply"><SharesChart annual={annual} /></Panel>
            <Panel title="Emissions, investment and cost"><EmissionsCostChart annual={annual} /></Panel>
          </div>
          {res?.summary && <Panel title="New capacity and final fleet"><p className="m4-note"><strong>New capacity:</strong> {techList(res.summary.total_new_capacity_mw)}</p><p className="m4-note"><strong>Final fleet:</strong> {techList(res.summary.final_capacity_mw)}</p></Panel>}
          <Panel title="Annual results">
            <Table head={['Year', 'Demand GWh', 'RE', 'Gas', 'Imports', 'CO₂ Mt', 'Invest. MUSD', 'Reserve', 'Cost MUSD']} rows={annual.map((a) => [a.year, fmt.num(a.demand_gwh), fmt.pct(a.renewable_share), fmt.pct(a.gas_share),
              fmt.pct(a.import_share), fmt.num(a.emissions_mt, 2), fmt.num(a.investment_musd), fmt.pct(a.reserve_margin_achieved), fmt.num(a.total_cost_musd)])} />
          </Panel>
        </>
      )}
      {operational && months && <OperationalView months={months} />}
      {!res && !r.points && run.kind !== 'pareto' && <Empty title="No result values">{r.message ?? 'This run did not produce a solution.'}</Empty>}

      <Validation r={r} />
      {res?.adequacy_issues && res.adequacy_issues.length > 0 && <Notice tone="warn">{res.adequacy_issues.join(' ')}</Notice>}
      {r.formulation && (
        <Panel title="Formulation" action={<span className="m4-note">{r.formulation.problem_class} · {r.formulation.horizon}</span>}>
          <p className="m4-note"><strong>Objective:</strong> {r.formulation.objective}</p>
          <p className="m4-note">{r.formulation.method_explanation}</p>
          <Table head={['Constraint', 'Expression', 'Values']} rows={r.formulation.constraints.map((c) => [c.name, <code key="e">{c.expression}</code>, c.values])} numericFrom={9} />
        </Panel>
      )}
      <Panel title="Data provenance and assumptions">
        <ProvenanceList items={r.provenance ?? []} />
        {r.demand_meta && <p className="m4-note">Demand pathway: {JSON.stringify(r.demand_meta)}</p>}
        {r.assumptions?.length > 0 && <ul className="m4-list">{r.assumptions.map((a, i) => <li key={i}>{a}</li>)}</ul>}
        {r.solver && <p className="m4-note">Solver {r.solver.name}: {r.solver.solves?.map((s) => `${s.step} ${s.termination} (${s.seconds}s)`).join(' · ')}</p>}
      </Panel>
    </div>
  );
}
