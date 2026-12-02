import { useState } from 'react';
import { Panel } from '../UI';
import { m4Post } from '../../lib/m4';
import type { RunDetail, RunSummary } from '../../types-m4';
import { DecisionTable } from './Strategies';
import { RunView } from './RunResults';
import { DataBadge, Empty, ErrorBox, Loader, StatusPill, Table, fmt, useM4 } from './common';
import { useQuery } from '@tanstack/react-query';

interface CompareRow { run_id: string; scenario_name: string; kind: string; status: string; feasible: boolean; data_status: string;
  total_cost_npv_musd?: number; total_investment_musd?: number; total_emissions_mt?: number; renewable_share_final_year?: number; gas_share_final_year?: number;
  dependence_share_horizon?: number; operating_cost_musd?: number; unserved_gwh?: number; problem_type?: string }

export function RunsComparison({ runId, setRunId }: { runId: string | null; setRunId: (id: string | null) => void }) {
  const runs = useM4<RunSummary[]>('/optimization?limit=100');
  const decisions = useM4<import('../../types-m4').Decision[]>('/decisions');
  const [checked, setChecked] = useState<string[]>([]);
  const detail = useM4<RunDetail>(runId ? `/optimization/${runId}` : null);
  const compare = useQuery({ queryKey: ['m4', 'compare', checked], enabled: checked.length >= 2,
    queryFn: () => m4Post<{ runs: CompareRow[]; data_status: string }>('/comparison', { run_ids: checked }) , retry: false });

  const toggle = (id: string) => setChecked((c) => (c.includes(id) ? c.filter((x) => x !== id) : [...c, id].slice(-10)));
  if (runs.error) return <ErrorBox error={runs.error} />;
  if (!runs.data) return <Loader />;

  return (
    <div className="m4-stack">
      <Panel title="Runs" action={<small>Tick two or more runs to compare them</small>}>
        {runs.data.length === 0 ? <Empty title="No runs yet">Run an optimization from the Scenario builder or the planning agent.</Empty> : (
          <Table head={['', 'Scenario', 'Kind', 'Status', 'Data', 'Cost NPV MUSD', 'CO₂ Mt', 'When', '']} numericFrom={5}
            rows={runs.data.map((r) => [<input key="c" type="checkbox" aria-label={`Compare ${r.scenario_name}`} checked={checked.includes(r.id)} onChange={() => toggle(r.id)} />,
              r.scenario_name, fmt.label(r.kind), <StatusPill status={r.status} key="s" />, <DataBadge status={r.data_status} key="d" />,
              r.summary ? fmt.num((r.summary as { total_cost_npv_musd?: number }).total_cost_npv_musd) : '—',
              r.summary ? fmt.num((r.summary as { total_emissions_mt?: number }).total_emissions_mt, 1) : '—', fmt.date(r.created_at),
              <button key="o" className="m4-btn m4-btn-small" onClick={() => setRunId(r.id)}>Open</button>])} />
        )}
      </Panel>
      {checked.length >= 2 && (
        <Panel title="Comparison">
          {compare.error ? <ErrorBox error={compare.error} /> : !compare.data ? <Loader label="Comparing…" /> : (
            <Table head={['Run', 'Status', 'Cost NPV', 'Invest.', 'CO₂ Mt', 'RE final', 'Gas final', 'Dependence', 'Operating cost', 'Unserved']}
              rows={compare.data.runs.map((r) => [r.scenario_name, <StatusPill status={r.status} key="s" />, fmt.num(r.total_cost_npv_musd), fmt.num(r.total_investment_musd), fmt.num(r.total_emissions_mt, 1),
                fmt.pct(r.renewable_share_final_year), fmt.pct(r.gas_share_final_year), fmt.pct(r.dependence_share_horizon), fmt.num(r.operating_cost_musd, 1), fmt.num(r.unserved_gwh, 1)])} />
          )}
          {compare.data?.data_status === 'MIXED' && <p className="m4-note">The compared runs use different data statuses (MIXED): comparisons are indicative.</p>}
        </Panel>
      )}
      {runId && (detail.error ? <ErrorBox error={detail.error} /> : !detail.data ? <Loader /> : <RunView run={detail.data} />)}
      {decisions.data && decisions.data.length > 0 && <Panel title="Decision history"><DecisionTable rows={decisions.data} /></Panel>}
    </div>
  );
}
