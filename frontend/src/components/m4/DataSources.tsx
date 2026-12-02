import { Panel } from '../UI';
import type { Provenance } from '../../types-m4';
import { DataBadge, ErrorBox, Loader, Notice, ProvenanceList, Table, fmt, useM4 } from './common';

interface Sources {
  overall_status: string; provenance: Provenance[]; integration_note: string;
  quality: { n_errors: number; n_warnings: number; issues: Record<string, unknown>[]; reconciliation_2024?: Record<string, unknown> };
  assumptions: { currency: string; technologies: Record<string, unknown>[]; retirements: Record<string, unknown>[]; system_parameters: Record<string, { value: unknown; unit?: string; note?: string }> };
}

export function DataSources() {
  const q = useM4<Sources>('/data/sources');
  if (q.error) return <ErrorBox error={q.error} />;
  if (!q.data) return <Loader />;
  const d = q.data; const a = d.assumptions;
  const techCols = a.technologies[0] ? Object.keys(a.technologies[0]).slice(0, 9) : [];
  return (
    <div className="m4-stack">
      <Panel title="Input datasets" action={<DataBadge status={d.overall_status} />}>
        <p className="m4-note">{d.integration_note}</p>
        <ProvenanceList items={d.provenance} />
      </Panel>
      <Panel title="Data quality checks">
        <p className="m4-note">{d.quality.n_errors} error(s), {d.quality.n_warnings} warning(s).</p>
        {d.quality.issues.length === 0 ? <Notice tone="ok">No issues found.</Notice> : <ul className="m4-list">{d.quality.issues.map((i, n) => <li key={n}>{String(i.message ?? JSON.stringify(i))}</li>)}</ul>}
        {d.quality.reconciliation_2024 && <pre className="m4-pre-box">{JSON.stringify(d.quality.reconciliation_2024, null, 2)}</pre>}
      </Panel>
      <Panel title={`Technology assumptions (${a.currency})`}>
        <Table head={techCols.map(fmt.label)} rows={a.technologies.map((t) => techCols.map((c) => typeof t[c] === 'number' ? fmt.num(t[c] as number, 3) : String(t[c])))} />
      </Panel>
      <Panel title="System parameters">
        <Table head={['Parameter', 'Value', 'Unit', 'Note']} numericFrom={9}
          rows={Object.entries(a.system_parameters).map(([k, v]) => [fmt.label(k), String(v.value), v.unit ?? '', v.note ?? ''])} />
      </Panel>
      {a.retirements.length > 0 && <Panel title="Scheduled retirements"><Table head={Object.keys(a.retirements[0]).map(fmt.label)} rows={a.retirements.map((r) => Object.values(r).map((v) => String(v ?? '')))} /></Panel>}
    </div>
  );
}
