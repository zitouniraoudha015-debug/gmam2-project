import { useQuery, useQueryClient } from '@tanstack/react-query';
import { AlertTriangle, CheckCircle2, Database, Info, LoaderCircle } from 'lucide-react';
import type { ReactNode } from 'react';
import { m4Get, m4Message } from '../../lib/m4';
import { Status } from '../UI';
import type { DataStatus } from '../../types-m4';

/** Cached GET against /api/v1/m4. `enabled=false` skips the request. */
export function useM4<T>(route: string | null, refetchMs?: number) {
  return useQuery({ queryKey: ['m4', route], queryFn: () => m4Get<T>(route as string), enabled: route !== null,
    refetchInterval: refetchMs, retry: false, staleTime: 5_000 });
}
export function useM4Refresh() {
  const client = useQueryClient();
  return (prefix?: string) => client.invalidateQueries({
    predicate: (q) => q.queryKey[0] === 'm4' && (!prefix || String(q.queryKey[1] ?? '').startsWith(prefix)),
  });
}

export const fmt = {
  num: (v: number | null | undefined, digits = 0) =>
    v === null || v === undefined || !Number.isFinite(v) ? '—' : v.toLocaleString('en-US', { maximumFractionDigits: digits, minimumFractionDigits: 0 }),
  pct: (v: number | null | undefined, digits = 1) =>
    v === null || v === undefined || !Number.isFinite(v) ? '—' : `${(v * 100).toLocaleString('en-US', { maximumFractionDigits: digits })}%`,
  date: (v: string | null | undefined) => (v ? new Date(v).toLocaleString('en-GB', { dateStyle: 'medium', timeStyle: 'short' }) : '—'),
  label: (s: string) => s.replaceAll('_', ' '),
};

export function DataBadge({ status }: { status?: DataStatus | string | null }) {
  const tone = status === 'REAL' ? 'green' : status === 'MIXED' ? 'blue' : 'orange';
  return <Status tone={tone}>{status ?? 'UNKNOWN'} data</Status>;
}

const STATUS_TONE: Record<string, 'green' | 'orange' | 'red' | 'blue'> = {
  optimal: 'green', simulated: 'blue', approved: 'green', pending_review: 'orange', awaiting_approval: 'orange',
  needs_clarification: 'orange', optimizing: 'blue', strategies_ready: 'green', infeasible: 'red', rejected: 'red',
  formulation_rejected: 'red', error: 'red', revision_requested: 'orange', superseded: 'blue', duplicate: 'blue',
};
export function StatusPill({ status }: { status: string }) {
  return <Status tone={STATUS_TONE[status] ?? 'blue'}>{fmt.label(status)}</Status>;
}

export function Notice({ tone = 'info', children }: { tone?: 'info' | 'warn' | 'ok' | 'error'; children: ReactNode }) {
  const Icon = tone === 'ok' ? CheckCircle2 : tone === 'info' ? Info : AlertTriangle;
  return <div className={`m4-notice m4-notice-${tone}`} role={tone === 'error' ? 'alert' : 'note'}><Icon size={16} /><div>{children}</div></div>;
}
export const ErrorBox = ({ error }: { error: unknown }) => <Notice tone="error">{m4Message(error)}</Notice>;
export const Busy = ({ children }: { children: ReactNode }) =>
  <div className="m4-busy"><LoaderCircle size={18} className="m4-spin" /> {children}</div>;
export const Loader = ({ label = 'Loading M4 data…' }: { label?: string }) =>
  <div className="loading-state"><Database size={24} /> {label}</div>;

export function Empty({ title, children }: { title: string; children?: ReactNode }) {
  return <div className="m4-empty"><Database size={24} /><strong>{title}</strong>{children && <span>{children}</span>}</div>;
}

export function Table({ head, rows, numericFrom = 1 }: { head: string[]; rows: ReactNode[][]; numericFrom?: number }) {
  return (
    <div className="m4-table-scroll">
      <table className="m4-table">
        <thead><tr>{head.map((h, i) => <th key={i} className={i >= numericFrom ? 'num' : ''}>{h}</th>)}</tr></thead>
        <tbody>{rows.map((r, i) => <tr key={i}>{r.map((c, j) => <td key={j} className={j >= numericFrom ? 'num' : ''}>{c}</td>)}</tr>)}</tbody>
      </table>
    </div>
  );
}

export function Metric({ label, value, hint }: { label: string; value: ReactNode; hint?: string }) {
  return <div className="m4-metric"><span>{label}</span><strong>{value}</strong>{hint && <small>{hint}</small>}</div>;
}

export function ProvenanceList({ items }: { items: { source: string; data_status: string; dataset_version: string; rows: number; path: string; warnings?: string[]; transformations?: string[] }[] }) {
  return (
    <div className="m4-prov">
      {items.map((p) => (
        <div key={p.source} className="m4-prov-item">
          <div><strong>{fmt.label(p.source)}</strong> <DataBadge status={p.data_status} /></div>
          <small>{p.dataset_version} · {p.rows} rows · {p.path}</small>
          {p.transformations?.map((t, i) => <small key={i}>↳ {t}</small>)}
          {p.warnings?.map((w, i) => <small key={i} className="m4-warn-text">⚠ {w}</small>)}
        </div>
      ))}
    </div>
  );
}
