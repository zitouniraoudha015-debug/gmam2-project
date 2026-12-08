import { Play, Plus, Save, ShieldCheck, Trash2, Zap } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { Panel } from '../UI';
import { m4Delete, m4Post } from '../../lib/m4';
import type { Formulation, RunDetail, Scenario, ScenarioConfig, YearValue } from '../../types-m4';
import { Busy, ErrorBox, Loader, Notice, Table, useM4, useM4Refresh } from './common';

interface Meta {
  objectives: Record<string, string>; technologies: string[]; demand_bases: string[]; methods: string[];
  m1_forecast_years: number[]; has_intervals: boolean; defaults: ScenarioConfig;
}

/** Client-side checks; the backend validates everything again against the schema and the data. */
export function validateScenario(c: ScenarioConfig): string[] {
  const e: string[] = [];
  if (!c.name || c.name.trim().length < 2) e.push('Scenario name must have at least 2 characters.');
  if (c.start_year < 2025) e.push('Start year must be after the 2024 reference year.');
  if (c.end_year < c.start_year) e.push('End year must be greater than or equal to the start year.');
  if (c.end_year > 2060) e.push('End year must be 2060 or earlier.');
  const lists: [string, YearValue[]][] = [['Renewable target', c.constraints.renewable_share_targets],
    ['Emission reduction target', c.constraints.emission_reduction_targets], ['Gas share limit', c.constraints.max_gas_share]];
  for (const [label, list] of lists) for (const t of list) {
    if (t.value < 0 || t.value > 100) e.push(`${label} ${t.year}: value must be within 0–100 %.`);
    if (t.year < c.start_year || t.year > c.end_year) e.push(`${label} year ${t.year} is outside the horizon.`);
  }
  const b = c.constraints;
  if (b.budget_total_musd !== null && b.budget_total_musd < 0) e.push('Budget cannot be negative.');
  if (b.annual_budget_musd !== null && b.budget_total_musd !== null && b.annual_budget_musd > b.budget_total_musd) e.push('Annual budget cannot exceed the total budget.');
  for (const k of ['reserve_margin_pct', 'max_import_share_pct', 'max_vre_share_monthly_pct'] as const)
    if (b[k] !== null && (b[k]! < 0 || b[k]! > 100)) e.push(`${k} must be within 0–100.`);
  const o = c.objective;
  if (o.method === 'weighted_sum' && Object.values(o.weights).filter((w) => w > 0).length < 2) e.push('Weighted sum needs at least two positive weights.');
  if (o.method === 'epsilon_constraint' && Object.keys(o.epsilon_bounds).length === 0) e.push('Epsilon-constraint needs at least one bounded objective.');
  if (o.method === 'epsilon_constraint' && o.primary in o.epsilon_bounds) e.push('The primary objective cannot be epsilon-bounded.');
  if (o.method === 'lexicographic' && new Set(o.priorities).size < 2) e.push('Lexicographic needs at least two distinct priorities.');
  return e;
}

const numOrNull = (s: string) => (s.trim() === '' ? null : Number(s));

function Num({ label, value, onChange, unit, placeholder, step = 'any' }: { label: string; value: number | null; onChange: (v: number | null) => void; unit?: string; placeholder?: string; step?: string }) {
  return (
    <label className="m4-field"><span>{label}{unit && <em> ({unit})</em>}</span>
      <input type="number" step={step} value={value ?? ''} placeholder={placeholder ?? 'none'} onChange={(e) => onChange(numOrNull(e.target.value))} /></label>
  );
}

function Targets({ label, unit, items, onChange, defaultYear }: { label: string; unit: string; items: YearValue[]; onChange: (v: YearValue[]) => void; defaultYear: number }) {
  return (
    <div className="m4-targets">
      <div className="m4-row-between"><strong>{label}</strong>
        <button type="button" className="m4-link" onClick={() => onChange([...items, { year: defaultYear, value: 0 }])}><Plus size={12} /> add</button></div>
      {items.length === 0 && <small>None</small>}
      {items.map((t, i) => (
        <div key={i} className="m4-row">
          <input aria-label={`${label} year`} type="number" value={t.year} onChange={(e) => onChange(items.map((x, j) => (j === i ? { ...x, year: Number(e.target.value) } : x)))} />
          <input aria-label={`${label} value`} type="number" value={t.value} onChange={(e) => onChange(items.map((x, j) => (j === i ? { ...x, value: Number(e.target.value) } : x)))} />
          <small>{unit}</small>
          <button type="button" aria-label="Remove" className="m4-icon-btn" onClick={() => onChange(items.filter((_, j) => j !== i))}><Trash2 size={14} /></button>
        </div>
      ))}
    </div>
  );
}

export function ScenarioBuilder({ onRun }: { onRun: (runId: string) => void }) {
  const meta = useM4<Meta>('/scenarios/meta');
  const scenarios = useM4<Scenario[]>('/scenarios');
  const refresh = useM4Refresh();
  const [cfg, setCfg] = useState<ScenarioConfig | null>(null);
  const [selected, setSelected] = useState('reference');
  const [errors, setErrors] = useState<string[]>([]);
  const [serverError, setServerError] = useState<unknown>(null);
  const [formulation, setFormulation] = useState<Formulation | null>(null);
  const [busy, setBusy] = useState<string | null>(null);
  const [saved, setSaved] = useState<string | null>(null);
  const editor = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!cfg && scenarios.data) {
      const ref = scenarios.data.find((s) => s.id === 'reference');
      if (ref) setCfg(structuredClone(ref.config));
    }
  }, [scenarios.data, cfg]);

  if (meta.error || scenarios.error) return <ErrorBox error={meta.error ?? scenarios.error} />;
  if (!meta.data || !scenarios.data || !cfg) return <Loader label="Loading scenario builder…" />;
  const m = meta.data;
  const all = scenarios.data;

  const set = (patch: (c: ScenarioConfig) => void) => { const n = structuredClone(cfg); patch(n); setCfg(n); setFormulation(null); setSaved(null); };
  const load = (id: string) => {
    if (id === '__new') setCfg({ ...structuredClone(m.defaults), name: 'Custom scenario' });
    else { const s = all.find((x) => x.id === id); if (s) setCfg(structuredClone(s.config)); }
    setSelected(id); setErrors([]); setServerError(null); setFormulation(null); setSaved(null);
    editor.current?.scrollTo({ top: 0, behavior: 'instant' });
  };
  const limit = (t: string) => cfg.constraints.technology_limits.find((l) => l.technology === t);
  const setLimit = (t: string, key: 'allow_investment' | 'max_annual_build_mw' | 'max_total_new_mw' | 'min_total_new_mw', v: boolean | number | null) =>
    set((c) => {
      let l = c.constraints.technology_limits.find((x) => x.technology === t);
      if (!l) { l = { technology: t, allow_investment: true, max_annual_build_mw: null, max_total_new_mw: null, min_total_new_mw: null }; c.constraints.technology_limits.push(l); }
      (l as unknown as Record<string, unknown>)[key] = v;
    });

  const act = async (kind: 'validate' | 'save' | 'optimize' | 'simulate' | 'pareto' | 'delete') => {
    const errs = kind === 'delete' ? [] : validateScenario(cfg);
    setErrors(errs); setServerError(null);
    if (errs.length) return;
    setBusy(kind);
    try {
      if (kind === 'validate') setFormulation((await m4Post<{ formulation: Formulation }>('/scenarios/validate', { config: cfg })).formulation);
      else if (kind === 'save') {
        const s = await m4Post<Scenario>('/scenarios', { config: cfg });
        setSaved(`Saved as scenario “${s.name}”.`); setSelected(s.id); refresh('/scenarios');
      } else if (kind === 'delete') {
        await m4Delete(`/scenarios/${selected}`); refresh('/scenarios'); load('reference');
      } else {
        const url = kind === 'optimize' ? '/optimization/run' : kind === 'simulate' ? '/simulation/run' : '/optimization/pareto';
        const run = await m4Post<RunDetail>(url, { scenario: cfg, ...(kind === 'pareto' ? { points: 6 } : {}) });
        refresh('/optimization'); refresh('/dashboard'); onRun(run.id);
      }
    } catch (e) { setServerError(e); } finally { setBusy(null); }
  };

  const o = cfg.objective;
  const objKeys = Object.keys(m.objectives);
  const custom = all.find((s) => s.id === selected && !s.is_predefined);

  return (
    <div className="m4-builder">
      <aside className="m4-side m4-builder-sidebar" aria-labelledby="m4-scenario-list-title">
        <h4 id="m4-scenario-list-title">Scenarios</h4>
        <div className="m4-builder-list">
          {all.map((s) => (
            <button key={s.id} className={`m4-list-btn ${selected === s.id ? 'on' : ''}`} aria-current={selected === s.id} onClick={() => load(s.id)}>
              <strong>{s.name}</strong><small>{s.is_predefined ? 'Predefined' : 'Custom'}</small></button>
          ))}
        </div>
        <button className="m4-btn" onClick={() => load('__new')}><Plus size={14} /> New custom scenario</button>
        {custom && <button className="m4-btn m4-btn-danger" disabled={!!busy} onClick={() => act('delete')}><Trash2 size={14} /> Delete this scenario</button>}
      </aside>
      <div className="m4-builder-editor m4-stack" ref={editor} role="region" aria-label="Scenario editor" tabIndex={0}>
        <div className="m4-actions">
          <button className="m4-btn" disabled={!!busy} onClick={() => act('validate')}><ShieldCheck size={15} /> Validate</button>
          <button className="m4-btn" disabled={!!busy} onClick={() => act('save')}><Save size={15} /> Save</button>
          <button className="m4-btn" disabled={!!busy} onClick={() => act('simulate')}><Zap size={15} /> Simulate existing fleet</button>
          <button className="m4-btn" disabled={!!busy} onClick={() => act('pareto')}>Pareto cost / CO₂</button>
          <button className="m4-btn m4-btn-primary" disabled={!!busy} onClick={() => act('optimize')}><Play size={15} /> Run optimization</button>
        </div>
        {errors.length > 0 && <Notice tone="error">{errors.join(' ')}</Notice>}
        {serverError !== null && <ErrorBox error={serverError} />}
        {saved && <Notice tone="ok">{saved}</Notice>}
        {busy && busy !== 'validate' && busy !== 'save' && busy !== 'delete' && <Busy>Solving with HiGHS… this can take several seconds.</Busy>}

        <Panel title="General">
          <div className="m4-form">
            <label className="m4-field m4-span2"><span>Name</span><input value={cfg.name} onChange={(e) => set((c) => { c.name = e.target.value; })} /></label>
            <Num label="Start year" value={cfg.start_year} step="1" onChange={(v) => set((c) => { c.start_year = v ?? 2027; })} />
            <Num label="End year" value={cfg.end_year} step="1" onChange={(v) => set((c) => { c.end_year = v ?? 2040; })} />
            <label className="m4-field m4-span4"><span>Description</span><textarea rows={2} value={cfg.description} onChange={(e) => set((c) => { c.description = e.target.value; })} /></label>
          </div>
        </Panel>

        <Panel title="Demand assumptions">
          <p className="m4-note">Complete M1 years: {m.m1_forecast_years.length ? `${m.m1_forecast_years[0]}–${m.m1_forecast_years[m.m1_forecast_years.length - 1]}` : 'none'}. Later years are extrapolated by M4 and labelled as such.</p>
          <div className="m4-form">
            <label className="m4-field"><span>M1 demand basis</span>
              <select value={cfg.demand.basis} onChange={(e) => set((c) => { c.demand.basis = e.target.value; })}>
                {m.demand_bases.map((b) => <option key={b} value={b} disabled={b !== 'forecast' && !m.has_intervals}>{b}</option>)}</select></label>
            <Num label="Efficiency savings by end" unit="%" value={cfg.demand.efficiency_savings_pct_by_end} onChange={(v) => set((c) => { c.demand.efficiency_savings_pct_by_end = v ?? 0; })} />
            <Num label="Demand multiplier" value={cfg.demand.demand_multiplier} onChange={(v) => set((c) => { c.demand.demand_multiplier = v ?? 1; })} />
            <Num label="Extrapolation growth" unit="%/yr" placeholder="CAGR of M1" value={cfg.demand.extrapolation_growth_pct} onChange={(v) => set((c) => { c.demand.extrapolation_growth_pct = v; })} />
          </div>
        </Panel>

        <Panel title="Policy and reliability constraints">
          <div className="m4-form m4-form-3">
            <Num label="Total investment budget" unit="MUSD" value={cfg.constraints.budget_total_musd} onChange={(v) => set((c) => { c.constraints.budget_total_musd = v; })} />
            <Num label="Annual investment limit" unit="MUSD/yr" value={cfg.constraints.annual_budget_musd} onChange={(v) => set((c) => { c.constraints.annual_budget_musd = v; })} />
            <Num label="Reserve margin" unit="%" placeholder="default 15" value={cfg.constraints.reserve_margin_pct} onChange={(v) => set((c) => { c.constraints.reserve_margin_pct = v; })} />
            <Num label="Max import share" unit="%" placeholder="default 10" value={cfg.constraints.max_import_share_pct} onChange={(v) => set((c) => { c.constraints.max_import_share_pct = v; })} />
            <Num label="Max variable RE share (monthly)" unit="%" placeholder="default 55" value={cfg.constraints.max_vre_share_monthly_pct} onChange={(v) => set((c) => { c.constraints.max_vre_share_monthly_pct = v; })} />
            <label className="m4-check"><input type="checkbox" checked={cfg.operating.allow_imports} onChange={(e) => set((c) => { c.operating.allow_imports = e.target.checked; })} /> Allow electricity imports</label>
          </div>
          <div className="m4-form m4-form-3">
            <Targets label="Min renewable share" unit="%" items={cfg.constraints.renewable_share_targets} defaultYear={2030} onChange={(v) => set((c) => { c.constraints.renewable_share_targets = v; })} />
            <Targets label="CO₂ reduction vs 2024" unit="%" items={cfg.constraints.emission_reduction_targets} defaultYear={2035} onChange={(v) => set((c) => { c.constraints.emission_reduction_targets = v; })} />
            <Targets label="Max gas share" unit="%" items={cfg.constraints.max_gas_share} defaultYear={2035} onChange={(v) => set((c) => { c.constraints.max_gas_share = v; })} />
          </div>
        </Panel>

        <Panel title="Technology deployment limits">
          <p className="m4-note">Empty fields use the documented technology assumptions.</p>
          <div className="m4-table-scroll"><table className="m4-table"><thead><tr><th>Technology</th><th>Investment allowed</th><th>Max MW / year</th><th>Max new MW total</th><th>Min new MW total</th></tr></thead>
            <tbody>{m.technologies.map((t) => { const l = limit(t); return (
              <tr key={t}><td><strong>{t}</strong></td>
                <td><input type="checkbox" checked={l?.allow_investment ?? true} onChange={(e) => setLimit(t, 'allow_investment', e.target.checked)} /></td>
                {(['max_annual_build_mw', 'max_total_new_mw', 'min_total_new_mw'] as const).map((k) => (
                  <td key={k}><input aria-label={`${t} ${k}`} type="number" className="m4-narrow" value={l?.[k] ?? ''} placeholder="default" onChange={(e) => setLimit(t, k, numOrNull(e.target.value))} /></td>))}
              </tr>); })}</tbody></table></div>
        </Panel>

        <Panel title="Operating and economic assumptions">
          <div className="m4-form m4-form-3">
            <Num label="Renewable availability multiplier" value={cfg.operating.renewable_availability_multiplier} onChange={(v) => set((c) => { c.operating.renewable_availability_multiplier = v ?? 1; })} />
            <Num label="Gas cost multiplier" value={cfg.operating.gas_cost_multiplier} onChange={(v) => set((c) => { c.operating.gas_cost_multiplier = v ?? 1; })} />
            <Num label="Discount rate" unit="fraction" placeholder="default 0.08" value={cfg.operating.discount_rate} onChange={(v) => set((c) => { c.operating.discount_rate = v; })} />
          </div>
        </Panel>

        <Panel title="Objective">
          <p className="m4-note">A single objective or a documented multi-objective method — never a hidden weighting.</p>
          <div className="m4-form m4-form-3">
            <label className="m4-field"><span>Method</span>
              <select value={o.method} onChange={(e) => set((c) => {
                c.objective.method = e.target.value;
                if (e.target.value === 'weighted_sum' && Object.keys(c.objective.weights).length < 2) c.objective.weights = { min_cost: 0.5, min_emissions: 0.5 };
                if (e.target.value === 'lexicographic' && c.objective.priorities.length < 2) c.objective.priorities = ['min_emissions', 'min_cost'];
                if (e.target.value === 'epsilon_constraint' && Object.keys(c.objective.epsilon_bounds).length === 0) c.objective.epsilon_bounds = { min_emissions: { mode: 'fraction', value: 0.5 } };
              })}>{m.methods.map((x) => <option key={x} value={x}>{x.replace('_', ' ')}</option>)}</select></label>
            {(o.method === 'single' || o.method === 'epsilon_constraint') && (
              <label className="m4-field m4-span2"><span>Primary objective</span>
                <select value={o.primary} onChange={(e) => set((c) => { c.objective.primary = e.target.value; delete c.objective.epsilon_bounds[e.target.value]; })}>
                  {objKeys.map((k) => <option key={k} value={k}>{m.objectives[k]}</option>)}</select></label>
            )}
          </div>
          {o.method === 'weighted_sum' && <div className="m4-form m4-form-3">{objKeys.map((k) => <Num key={k} label={k} value={o.weights[k] ?? null} onChange={(v) => set((c) => { if (!v) delete c.objective.weights[k]; else c.objective.weights[k] = v; })} />)}</div>}
          {o.method === 'epsilon_constraint' && <div className="m4-form m4-form-3">{objKeys.filter((k) => k !== o.primary).map((k) => (
            <Num key={k} label={`${k} bound (0 = best, 1 = worst)`} value={o.epsilon_bounds[k]?.value ?? null} onChange={(v) => set((c) => { if (v === null) delete c.objective.epsilon_bounds[k]; else c.objective.epsilon_bounds[k] = { mode: 'fraction', value: v }; })} />))}</div>}
          {o.method === 'lexicographic' && <div className="m4-form m4-form-3">
            {[0, 1, 2].map((i) => (
              <label key={i} className="m4-field"><span>Priority {i + 1}</span>
                <select value={o.priorities[i] ?? ''} onChange={(e) => set((c) => { const p = [...c.objective.priorities]; p[i] = e.target.value; c.objective.priorities = p.filter(Boolean); })}>
                  <option value="">{i < 2 ? '—' : '(none)'}</option>{objKeys.map((k) => <option key={k} value={k}>{k}</option>)}</select></label>))}
            <Num label="Tolerance" unit="%" value={o.lexicographic_tolerance_pct} onChange={(v) => set((c) => { c.objective.lexicographic_tolerance_pct = v ?? 1; })} /></div>}
        </Panel>

        {formulation && (
          <Panel title="Validated formulation" action={<span className="m4-note">{formulation.problem_class} · {formulation.horizon}</span>}>
            <p className="m4-note"><strong>Objective:</strong> {formulation.objective}</p>
            <p className="m4-note">{formulation.method_explanation}</p>
            <Table head={['Constraint', 'Expression', 'Values']} rows={formulation.constraints.map((c) => [c.name, <code key="e">{c.expression}</code>, c.values])} numericFrom={9} />
            <ul className="m4-list">{formulation.assumptions.map((a, i) => <li key={i}>{a}</li>)}</ul>
          </Panel>
        )}
      </div>
    </div>
  );
}
