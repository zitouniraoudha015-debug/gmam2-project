import { Bot, Database, GitCompare, LayoutDashboard, ListChecks, SlidersHorizontal } from 'lucide-react';
import { useState } from 'react';
import { PageHeading } from '../components/UI';
import { DataBadge, Notice, useM4 } from '../components/m4/common';
import { DataSources } from '../components/m4/DataSources';
import { Overview } from '../components/m4/Overview';
import { PlanningAgent } from '../components/m4/PlanningAgent';
import { RunsComparison } from '../components/m4/RunsComparison';
import { ScenarioBuilder } from '../components/m4/ScenarioBuilder';
import { Strategies } from '../components/m4/Strategies';
import '../m4-optimization.css';

type Tab = 'overview' | 'builder' | 'runs' | 'agent' | 'strategies' | 'data';
const TABS: { key: Tab; title: string; subtitle: string; icon: typeof Database }[] = [
  { key: 'overview', title: 'Overview', subtitle: 'System, demand, data status', icon: LayoutDashboard },
  { key: 'builder', title: 'Scenario Builder', subtitle: 'Optimize, simulate, Pareto', icon: SlidersHorizontal },
  { key: 'runs', title: 'Runs & Comparison', subtitle: 'Saved results', icon: GitCompare },
  { key: 'agent', title: 'Planning Agent', subtitle: 'Guided, approval-based', icon: Bot },
  { key: 'strategies', title: 'Strategies', subtitle: 'Roadmaps and review', icon: ListChecks },
  { key: 'data', title: 'Data & Assumptions', subtitle: 'Provenance, MOCK / REAL', icon: Database },
];

export function M4OptimizationPage() {
  const [tab, setTab] = useState<Tab>('overview');
  const [runId, setRunId] = useState<string | null>(null);
  const [strategyRequest, setStrategyRequest] = useState<string | null>(null);
  const health = useM4<{ status: string; solver: string | null; data_status: string | null; data_error: string | null; llm_configured: boolean }>('/health');

  const openRun = (id: string) => { setRunId(id); setTab('runs'); };
  const h = health.data;

  return (
    <div className="m4-workspace">
      <PageHeading title="M4 — Energy Transition Scenario Optimization"
        description="Simulate scenarios, optimize capacity expansion under explicit constraints with Pyomo + HiGHS, and plan with a human-approved agent. Infeasible requests are reported, never smoothed over." />
      <div className="m4-statusbar">
        {h ? <>
          <span><i className={`m4-dot ${h.status === 'ok' ? '' : 'bad'}`} /> Module {h.status}</span>
          <span>Solver: {h.solver ?? 'unavailable'}</span>
          <span>Inputs: {h.data_status ? <DataBadge status={h.data_status} /> : 'not loaded'}</span>
          <span>Agent: {h.llm_configured ? 'LLM-assisted' : 'deterministic'}</span>
        </> : <span>Checking module…</span>}
      </div>
      {h && (h.data_error || !h.solver) && <Notice tone="error">{h.data_error ?? 'No MILP solver is available (install highspy).'}</Notice>}
      <div className="m4-tabs" role="tablist">
        {TABS.map(({ key, title, subtitle, icon: Icon }) => (
          <button key={key} role="tab" aria-selected={tab === key} className={`m4-tab ${tab === key ? 'on' : ''}`} onClick={() => setTab(key)}>
            <Icon size={16} /><span><strong>{title}</strong><small>{subtitle}</small></span></button>
        ))}
      </div>
      {tab === 'overview' && <Overview openRun={openRun} />}
      {tab === 'builder' && <ScenarioBuilder onRun={openRun} />}
      {tab === 'runs' && <RunsComparison runId={runId} setRunId={setRunId} />}
      {tab === 'agent' && <PlanningAgent onOpenStrategies={(id) => { setStrategyRequest(id); setTab('strategies'); }} />}
      {tab === 'strategies' && <Strategies requestId={strategyRequest} onClearRequest={() => setStrategyRequest(null)} />}
      {tab === 'data' && <DataSources />}
    </div>
  );
}
