import {
  CheckCircle2,
  Database,
  FileText,
  Zap,
} from 'lucide-react';
import { useQuery } from '@tanstack/react-query';

import { DemoNotice, ErrorState, Loading, PageHeading, Panel, Stat, Status } from '../components/UI';
import { useRuns } from '../hooks/useEnergyData';
import { api } from '../lib/api';
import type { Run } from '../types';

export function DataPage() {
  const datasets = useQuery({ queryKey: ['datasets'], queryFn: () => api<{ items: { name: string; rows: number; version: string; status: string }[] }>('/datasets') });
  const runs = useRuns();

  if (datasets.isPending || runs.isPending) return <Loading />;
  if (datasets.error || runs.error) return <ErrorState error={datasets.error || runs.error} />;

  return (
    <>
      <PageHeading title="Data & Results" description="Browse local CSV datasets, generated model artifacts and execution history." />
      <DemoNotice />
      <div className="stats-grid">
        <Stat label="CSV datasets" value={datasets.data.items.length} subtitle="Validated folder · demonstration" icon={Database} />
        <Stat label="Run manifests" value={runs.data.items.length} subtitle="File-backed execution logs" icon={Zap} />
        <Stat label="Persistence" value="CSV / JSON" subtitle="No database required" icon={FileText} tone="blue" />
        <Stat label="Data quality" value="Demo" subtitle="Synthetic data marker" icon={CheckCircle2} tone="purple" />
      </div>
      <Panel title="Dataset inventory">
        <div className="table-scroll"><table><thead><tr><th>CSV file</th><th>Rows</th><th>Dataset version</th><th>Status</th></tr></thead><tbody>
          {datasets.data.items.map((item) => <tr key={item.name}><td><Database size={15} className="table-icon" />{item.name}</td><td>{item.rows}</td><td>{item.version}</td><td><Status tone="blue">{item.status}</Status></td></tr>)}
        </tbody></table></div>
      </Panel>
      <Panel title="Local run history">
        <div className="table-scroll"><table><thead><tr><th>Run ID</th><th>Model</th><th>Status</th><th>Version</th><th>Created</th></tr></thead><tbody>
          {runs.data.items.length === 0 ? <tr><td colSpan={5}>No runs have been started yet. Use the M1 what-if or M4 scenario form to create a file-backed run.</td></tr> : runs.data.items.map((run: Run) => <tr key={run.run_id}><td><code>{run.run_id}</code></td><td>{run.model}</td><td><Status tone={run.status === 'NEEDS_INPUT' ? 'orange' : 'blue'}>{run.status}</Status></td><td>{run.dataset_version}</td><td>{new Date(run.created_at).toLocaleString()}</td></tr>)}
        </tbody></table></div>
      </Panel>
    </>
  );
}
