import { Bot, GitCompare, ListChecks, SlidersHorizontal } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { PageHeading } from '../components/UI';
import { Notice, useM4 } from '../components/m4/common';
import { PlanningAgent } from '../components/m4/PlanningAgent';
import { RunsComparison } from '../components/m4/RunsComparison';
import { ScenarioBuilder } from '../components/m4/ScenarioBuilder';
import { Strategies } from '../components/m4/Strategies';
import '../m4-optimization.css';

type Tab = 'builder' | 'runs' | 'agent' | 'strategies';
const SCROLLABLE_TABS: readonly Tab[] = ['builder', 'agent', 'strategies'];
const TABS: { key: Tab; title: string; subtitle: string; icon: typeof Bot }[] = [
  { key: 'builder', title: 'Scenario Builder', subtitle: 'Optimize, simulate, Pareto', icon: SlidersHorizontal },
  { key: 'runs', title: 'Runs & Comparison', subtitle: 'Saved results', icon: GitCompare },
  { key: 'agent', title: 'Planning Agent', subtitle: 'Guided, approval-based', icon: Bot },
  { key: 'strategies', title: 'Strategies', subtitle: 'Roadmaps and review', icon: ListChecks },
];

export function M4OptimizationPage() {
  const [tab, setTab] = useState<Tab>('builder');
  const [runId, setRunId] = useState<string | null>(null);
  const [strategyRequest, setStrategyRequest] = useState<string | null>(null);
  const health = useM4<{ status: string; solver: string | null; data_status: string | null; data_error: string | null; llm_configured: boolean }>('/health');

  const workspacePanel = useRef<HTMLElement>(null);
  const scrollToWorkspacePanel = () => {
    const behavior = window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth';
    workspacePanel.current?.scrollIntoView({ block: 'start', behavior });
  };
  useEffect(() => {
    if (SCROLLABLE_TABS.includes(tab)) scrollToWorkspacePanel();
  }, [tab]);
  const openTab = (next: Tab) => {
    if (next === tab && SCROLLABLE_TABS.includes(next)) scrollToWorkspacePanel();
    setTab(next);
  };

  const openRun = (id: string) => { setRunId(id); setTab('runs'); };
  const h = health.data;

  return (
    <div className="m4-workspace">
      <PageHeading title="M4 — Energy Transition Scenario Optimization"
        description="Simulate scenarios, optimize capacity expansion under explicit constraints with Pyomo + HiGHS, and plan with a human-approved agent. Infeasible requests are reported, never smoothed over." />
      {h && (h.data_error || !h.solver) && <Notice tone="error">{h.data_error ?? 'No MILP solver is available (install highspy).'}</Notice>}
      <div className="m4-tabs" role="tablist">
        {TABS.map(({ key, title, subtitle, icon: Icon }) => (
          <button key={key} role="tab" aria-selected={tab === key} className={`m4-tab ${tab === key ? 'on' : ''}`} onClick={() => openTab(key)}>
            <Icon size={16} /><span><strong>{title}</strong><small>{subtitle}</small></span></button>
        ))}
      </div>
      {tab === 'builder' && (
        <section className="m4-builder-anchor" ref={workspacePanel} aria-label="Scenario Builder workspace">
          <ScenarioBuilder onRun={openRun} />
        </section>
      )}
      {tab === 'runs' && <RunsComparison runId={runId} setRunId={setRunId} />}
      {tab === 'agent' && (
        <section className="m4-agent-anchor" ref={workspacePanel} aria-label="Planning Agent workspace">
          <PlanningAgent onOpenStrategies={(id) => { setStrategyRequest(id); setTab('strategies'); }} />
        </section>
      )}
      {tab === 'strategies' && (
        <section className="m4-strategies-anchor" ref={workspacePanel} aria-label="Strategies workspace">
          <Strategies requestId={strategyRequest} onClearRequest={() => setStrategyRequest(null)} />
        </section>
      )}
    </div>
  );
}
