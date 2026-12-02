import { Fragment, useMemo, useState } from 'react';
import type { ReactNode } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import ReactECharts from 'echarts-for-react';
import type { EChartsOption } from 'echarts';
import { Activity, CheckCircle2, Download, Layers, RefreshCw, ShieldAlert, TriangleAlert } from 'lucide-react';

import { api, post } from '../lib/api';
import { ErrorState, Loading, PageHeading, Panel, Stat } from '../components/UI';
import '../m2-anomalies.css';

/* ------------------------------------------------------------------ types */
type SeriesName = 'consumption' | 'production';
type Tab = 'timeline' | 'diagnostics' | 'detectors';

type Status = {
  available: boolean;
  missing: string[];
  fusion: { version: string | null; generated_utc: string | null; rule: string | null; inputs_changed_since_fusion: boolean | null };
  detectors: {
    isolation_forest: { run_id: string | null; model_version: string | null; status: string | null };
    stl: Record<string, { run_id: string | null; model_version: string | null; status: string | null }>;
  };
};
type SeriesOverview = {
  n_months: number; period: [string, string]; status_counts: Record<string, number>;
  single_detector_candidates: number; months_with_three_detectors: number;
  proxy_series_months: number; covid_window_months: number;
};
type Overview = {
  generated_utc: string; rule: string; caveats: string[];
  to_diagnose: { n_rows: number };
  series: Record<SeriesName, SeriesOverview>;
};
type SeriesRow = {
  month: string; final_status: string; priority_level: number | null; candidate_type: string | null;
  flagging_detectors: string | null; available_detectors: string | null; detectors_available: number;
  final_score: number | null; stl_z: number | null; z_robust_value: number | null;
  if_score: number | null; if_threshold: number | null; warnings: string | null;
  actual_gwh: number | null; expected_stl_gwh: number | null;
};
type DiagRow = {
  type_serie: string; month: string; final_status: string; priority_level: number | null;
  candidate_type: string | null; flagging_detectors: string | null; available_detectors: string | null;
  unavailable_detectors: string | null; detectors_disagree: boolean | null; if_disagrees: boolean | null;
  evidence_coverage: string | null; stl_alert_level: string | null; stl_z: number | null;
  z_robust_value: number | null; if_margin: number | null; warnings: string | null;
};
type Perf = {
  isolation_forest: { series: string; c: number; injected_sign: string; magnitude_pct: number; precision: number; recall: number; f1: number; false_alarm_rate: number }[];
  stl: { series: string; magnitude_pct: number; alert_rule: string; threshold: number; precision: number; recall: number; f1: number; false_alert_rate: number }[];
  note: string;
};
type Table = { columns: string[]; items: Record<string, string | number | null>[] };

/* ---------------------------------------------------------------- labels */
const STATUS_LABEL: Record<string, string> = {
  anomalie_confirmee: 'Confirmed', anomalie_candidate: 'Candidate',
  aucune_anomalie_detectee: 'No anomaly detected', non_evaluable: 'Not evaluable',
};
const DET: Record<string, string> = { IF: 'Isolation Forest', STL: 'Robust STL', Z: 'Robust Z' };
const COVERAGE: Record<string, string> = {
  complete: 'Complete (3 of 3 detectors)', partielle: 'Partial (2 of 3)', minimale: 'Minimal (1 of 3)', aucune: 'None',
};
const WARNING: Record<string, string> = {
  serie_proxy_STL: 'Proxy series used for STL', fenetre_COVID: 'COVID window (Mar–Jun 2020)',
};
const COLORS = { confirmed: '#c0473b', p2: '#e08a1e', p3: '#c9a227', line: '#3678bb', expected: '#9fb7bc' };

const detNames = (s?: string | null) => (s ? s.split(';').map((x) => DET[x] ?? x).join(', ') : '—');
const warnings = (s?: string | null) => (s ? s.split(';').map((x) => WARNING[x] ?? x).join('; ') : '—');
const fmt = (x: number | null | undefined, d = 2) =>
  x === null || x === undefined ? '—' : x.toLocaleString('en-US', { maximumFractionDigits: d });
const seriesLabel = (s: string) => (s === 'consommation' || s === 'consumption' ? 'Consumption' : 'Production');
const candidateLabel = (t?: string | null) => {
  if (!t) return '—';
  if (t === 'paire_STL_Z_IF_indispo') return 'STL + Z agree; IF unavailable';
  if (t === 'paire_STL_Z_IF_silencieux') return 'STL + Z agree; IF silent';
  if (t.startsWith('signal_unique_')) return `Single signal (${DET[t.replace('signal_unique_', '')] ?? t})`;
  return t;
};
/** Translate the few French words that appear in validation table labels. */
const en = (x: string | number | null | undefined) =>
  typeof x === 'number' ? fmt(x, 3)
    : (x ?? '—').replaceAll('consommation', 'Consumption').replaceAll('production', 'Production')
      .replaceAll(' seul', ' only').replaceAll('PERMISSIF', 'PERMISSIVE').replaceAll('dispo', 'available')
      .replaceAll('tous mois communs', 'all common months').replace(/(\d),(\d)/g, '$1.$2');

function pill(status: string, priority: number | null): { cls: string; text: string } {
  if (status === 'anomalie_confirmee') return { cls: 'confirmed', text: 'Confirmed' };
  if (status === 'anomalie_candidate') return priority === 2 ? { cls: 'p2', text: 'Candidate · pair' } : { cls: 'p3', text: 'Candidate · single' };
  return { cls: status === 'non_evaluable' ? 'na' : 'none', text: STATUS_LABEL[status] ?? status };
}
const Pill = ({ status, priority }: { status: string; priority: number | null }) => {
  const p = pill(status, priority);
  return <span className={`m2-pill ${p.cls}`}>{p.text}</span>;
};

function downloadCsv(name: string, rows: Record<string, unknown>[]) {
  if (!rows.length) return;
  const cols = Object.keys(rows[0]);
  const esc = (v: unknown) => `"${String(v ?? '').replaceAll('"', '""')}"`;
  const text = [cols.join(','), ...rows.map((r) => cols.map((c) => esc(r[c])).join(','))].join('\n');
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([text], { type: 'text/csv;charset=utf-8' }));
  a.download = name;
  a.click();
  URL.revokeObjectURL(a.href);
}

const Notice = ({ tone = 'warn', children }: { tone?: 'warn' | 'error' | 'info'; children: ReactNode }) => (
  <div className={`m2-notice ${tone === 'warn' ? '' : tone}`} role="note">
    <TriangleAlert size={15} style={{ flex: 'none', marginTop: 1 }} /><div>{children}</div>
  </div>
);

/* ------------------------------------------------------------------ page */
export function M2AnomaliesPage() {
  const qc = useQueryClient();
  const [series, setSeries] = useState<SeriesName>('consumption');
  const [tab, setTab] = useState<Tab>('timeline');

  const status = useQuery({ queryKey: ['m2', 'status'], queryFn: () => api<Status>('/m2/status') });
  const overview = useQuery({ queryKey: ['m2', 'overview'], queryFn: () => api<Overview>('/m2/overview') });
  const refresh = useMutation({
    mutationFn: () => post<{ accepted: boolean }>('/m2/refresh', {}),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['m2'] }),
  });

  if (overview.isPending || status.isPending) return <Loading />;
  if (overview.error) return <ErrorState error={overview.error} />;
  const st = status.data;
  const ov = overview.data;
  const so = ov?.series[series];
  if (!st || !ov || !so) return <ErrorState error="M2 outputs are not available. Check the M2 run status." />;

  const changed = st.fusion.inputs_changed_since_fusion === true;
  const dotClass = !st.available ? 'bad' : changed ? 'warn' : '';
  const counts = so.status_counts;

  return (
    <div className="m2-workspace">
      <PageHeading title="M2 — Anomaly Detection"
        description="Three independent detectors flag unusual months in Tunisian electricity consumption and production. Flagged months are candidates to investigate, not proven faults and not identified causes." />

      <div className="m2-statusbar">
        <span><i className={`m2-dot ${dotClass}`} />{st.available ? 'Outputs available' : 'Outputs incomplete'}</span>
        <span>Fusion v{st.fusion.version ?? '?'} · {st.fusion.generated_utc ? new Date(st.fusion.generated_utc).toUTCString().replace('GMT', 'UTC') : 'no run'}</span>
        <span>Isolation Forest: {st.detectors.isolation_forest.run_id ?? '—'} ({st.detectors.isolation_forest.status ?? '—'})</span>
        <span>STL: {st.detectors.stl[series]?.run_id ?? '—'}</span>
        <span className="m2-spacer" />
        <button className="m2-btn m2-btn-primary" onClick={() => refresh.mutate()} disabled={refresh.isPending}
          title="Recompute the fusion and its validation tables from the saved detector outputs. Does not re-run the detectors.">
          <RefreshCw size={14} className={refresh.isPending ? 'm2-spin' : ''} /> Refresh fusion
        </button>
      </div>

      <div className="m2-stack">
        {refresh.error && <Notice tone="error">{refresh.error instanceof Error ? refresh.error.message : String(refresh.error)}</Notice>}
        {!st.available && <Notice tone="error">Missing M2 files: {st.missing.join(', ') || 'fusion run info'}. Nothing is shown in place of them.</Notice>}
        {changed && <Notice>Detector output files changed after this fusion was computed. Use “Refresh fusion” to recompute it.</Notice>}

        <div className="m2-toolbar">
          <div className="m2-seg" role="tablist" aria-label="Series">
            {(['consumption', 'production'] as const).map((s) => (
              <button key={s} className={series === s ? 'on' : ''} onClick={() => setSeries(s)}>{seriesLabel(s)}</button>
            ))}
          </div>
          <span className="m2-muted">{so.n_months} months · {so.period[0]} → {so.period[1]}</span>
        </div>

        <div className="stats-grid">
          <Stat label="Confirmed" value={counts.anomalie_confirmee ?? 0} subtitle="Isolation Forest + a residual detector" icon={ShieldAlert} tone="red" />
          <Stat label="Candidates" value={counts.anomalie_candidate ?? 0} subtitle={`${so.single_detector_candidates} flagged by a single detector`} icon={Activity} />
          <Stat label="Three-detector months" value={so.months_with_three_detectors} subtitle={`of ${so.n_months} months in the series`} icon={Layers} tone="blue" />
          <Stat label="Months to diagnose" value={(counts.anomalie_confirmee ?? 0) + (counts.anomalie_candidate ?? 0)} subtitle="Confirmed + candidates, this series" icon={CheckCircle2} tone="purple" />
        </div>

        <div className="m2-tabs" role="tablist">
          {([['timeline', 'Timeline', 'Observed demand and flagged months'],
             ['diagnostics', 'Diagnostic list', 'Prioritised months to review'],
             ['detectors', 'Detectors & validation', 'Rule, self-tests, stability']] as const).map(([key, title, sub]) => (
            <button key={key} role="tab" aria-selected={tab === key} className={`m2-tab ${tab === key ? 'on' : ''}`} onClick={() => setTab(key)}>
              <strong>{title}</strong><small>{sub}</small>
            </button>
          ))}
        </div>

        {tab === 'timeline' && <TimelineTab series={series} overview={so} />}
        {tab === 'diagnostics' && <DiagnosticsTab series={series} />}
        {tab === 'detectors' && <DetectorsTab series={series} overview={ov} />}

        <Panel title="How to read these results">
          <ul className="m2-muted" style={{ margin: 0, paddingLeft: 18 }}>{ov.caveats.map((c) => <li key={c}>{c}</li>)}</ul>
        </Panel>
      </div>
    </div>
  );
}

/* -------------------------------------------------------------- timeline */
function TimelineTab({ series, overview }: { series: SeriesName; overview: SeriesOverview }) {
  const q = useQuery({ queryKey: ['m2', 'series', series], queryFn: () => api<{ items: SeriesRow[] }>(`/m2/series/${series}`) });
  const rows = q.data?.items;

  const { timeline, byYear } = useMemo(() => {
    if (!rows) return { timeline: null, byYear: null };
    const months = rows.map((r) => r.month);
    const byMonth = new Map(rows.map((r) => [r.month, r]));
    const point = (r: SeriesRow) => [r.month, r.actual_gwh];
    const flagged = (pred: (r: SeriesRow) => boolean) => rows.filter((r) => pred(r) && r.actual_gwh !== null).map(point);
    const proxy = rows.filter((r) => (r.warnings ?? '').includes('serie_proxy_STL')).map((r) => r.month);
    const areas: [Record<string, unknown>, Record<string, unknown>][] = [];
    if (months.includes('2020-03') && months.includes('2020-06'))
      areas.push([{ name: 'COVID window', xAxis: '2020-03', itemStyle: { color: 'rgba(54,120,187,.10)' } }, { xAxis: '2020-06' }]);
    if (proxy.length) areas.push([{ name: 'Proxy series (STL)', xAxis: proxy[0], itemStyle: { color: 'rgba(150,150,150,.12)' } }, { xAxis: proxy[proxy.length - 1] }]);

    const tl: EChartsOption = {
      grid: { left: 56, right: 24, top: 40, bottom: 70 },
      legend: { top: 4, textStyle: { fontSize: 11 } },
      tooltip: {
        trigger: 'axis',
        formatter: (raw: unknown) => {
          const first = (Array.isArray(raw) ? raw[0] : raw) as { axisValue?: string } | undefined;
          const r = first?.axisValue ? byMonth.get(first.axisValue) : undefined;
          if (!r) return '';
          const label = r.final_status === 'anomalie_candidate' ? `${STATUS_LABEL[r.final_status]} · ${candidateLabel(r.candidate_type)}` : STATUS_LABEL[r.final_status] ?? r.final_status;
          return `<b>${r.month}</b><br/>Observed: ${fmt(r.actual_gwh, 1)} GWh<br/>Status: ${label}`
            + `<br/>Flagged by: ${detNames(r.flagging_detectors)}<br/>Judged by: ${detNames(r.available_detectors)}`
            + `<br/>STL z: ${fmt(r.stl_z)} · Robust Z: ${fmt(r.z_robust_value)}`
            + (r.warnings ? `<br/><i>${warnings(r.warnings)}</i>` : '');
        },
      },
      dataZoom: [{ type: 'inside' }, { type: 'slider', height: 18, bottom: 14 }],
      xAxis: { type: 'category', data: months, axisLabel: { fontSize: 10 } },
      yAxis: { type: 'value', name: 'GWh', scale: true, nameTextStyle: { fontSize: 10 } },
      series: [
        { name: 'Observed', type: 'line', showSymbol: false, connectNulls: false, lineStyle: { width: 1.6, color: COLORS.line }, itemStyle: { color: COLORS.line },
          data: rows.map((r) => r.actual_gwh),
          markArea: areas.length ? { silent: true, label: { fontSize: 10, color: '#5b7a82' }, data: areas as never } : undefined },
        { name: 'Confirmed', type: 'scatter', symbolSize: 13, itemStyle: { color: COLORS.confirmed }, z: 5, data: flagged((r) => r.final_status === 'anomalie_confirmee') },
        { name: 'Candidate: STL + Z pair', type: 'scatter', symbolSize: 10, itemStyle: { color: COLORS.p2 }, z: 4, data: flagged((r) => r.final_status === 'anomalie_candidate' && r.priority_level === 2) },
        { name: 'Candidate: single signal', type: 'scatter', symbolSize: 8, itemStyle: { color: COLORS.p3 }, z: 3, data: flagged((r) => r.final_status === 'anomalie_candidate' && r.priority_level === 3) },
      ],
    };

    const years = [...new Set(rows.map((r) => r.month.slice(0, 4)))];
    const count = (year: string, status: string) => rows.filter((r) => r.month.startsWith(year) && r.final_status === status).length;
    const yr: EChartsOption = {
      grid: { left: 40, right: 16, top: 36, bottom: 28 },
      legend: { top: 4, textStyle: { fontSize: 11 } },
      tooltip: { trigger: 'axis' },
      xAxis: { type: 'category', data: years, axisLabel: { fontSize: 10 } },
      yAxis: { type: 'value', minInterval: 1, name: 'Months', nameTextStyle: { fontSize: 10 } },
      series: [
        { name: 'Confirmed', type: 'bar', stack: 'n', itemStyle: { color: COLORS.confirmed }, data: years.map((y) => count(y, 'anomalie_confirmee')) },
        { name: 'Candidate', type: 'bar', stack: 'n', itemStyle: { color: COLORS.p2 }, data: years.map((y) => count(y, 'anomalie_candidate')) },
      ],
    };
    return { timeline: tl, byYear: yr };
  }, [rows]);

  if (q.isPending) return <Loading />;
  if (q.error) return <ErrorState error={q.error} />;

  return (
    <>
      {overview.proxy_series_months > 0 && (
        <Notice>{overview.proxy_series_months} consumption months (shaded grey) use a proxy series as STL input, so STL-based flags there are less reliable. Shaded blue marks the COVID window (Mar–Jun 2020).</Notice>
      )}
      <Panel title="Observed demand and flagged months">
        {timeline && <ReactECharts option={timeline} style={{ height: 380 }} notMerge />}
        <p className="m2-muted">Gaps in the line are months with no observation. A marker shows the final fused status; the absence of a marker is the absence of a signal, not proof of normality.</p>
      </Panel>
      <Panel title="Flagged months per year">
        {byYear && <ReactECharts option={byYear} style={{ height: 240 }} notMerge />}
      </Panel>
    </>
  );
}

/* ------------------------------------------------------------ diagnostics */
function DiagnosticsTab({ series }: { series: SeriesName }) {
  const q = useQuery({ queryKey: ['m2', 'diagnostics'], queryFn: () => api<{ items: DiagRow[] }>('/m2/diagnostics?limit=2000') });
  const [scope, setScope] = useState<'selected' | 'all'>('selected');
  const [statusF, setStatusF] = useState('ALL');
  const [prio, setPrio] = useState('ALL');
  const [open, setOpen] = useState<string | null>(null);

  const rows = useMemo(() => (q.data?.items ?? []).filter((r) =>
    (scope === 'all' || seriesLabel(r.type_serie).toLowerCase() === seriesLabel(series).toLowerCase())
    && (statusF === 'ALL' || r.final_status === statusF)
    && (prio === 'ALL' || String(r.priority_level) === prio)), [q.data, scope, statusF, prio, series]);

  if (q.isPending) return <Loading />;
  if (q.error) return <ErrorState error={q.error} />;

  return (
    <Panel title="Months to diagnose"
      action={<button className="m2-btn" disabled={!rows.length} onClick={() => downloadCsv('m2_months_to_diagnose.csv', rows.map((r) => ({
        series: seriesLabel(r.type_serie), month: r.month, status: STATUS_LABEL[r.final_status], priority: r.priority_level,
        type: candidateLabel(r.candidate_type), flagged_by: detNames(r.flagging_detectors), judged_by: detNames(r.available_detectors),
        evidence: COVERAGE[r.evidence_coverage ?? ''] ?? '', stl_z: r.stl_z, robust_z: r.z_robust_value, warnings: warnings(r.warnings) })))}>
        <Download size={14} /> CSV</button>}>
      <div className="m2-filters" style={{ marginBottom: 10 }}>
        <select value={scope} onChange={(e) => setScope(e.target.value as 'selected' | 'all')}>
          <option value="selected">{seriesLabel(series)} only</option><option value="all">Both series</option>
        </select>
        <select value={statusF} onChange={(e) => setStatusF(e.target.value)}>
          <option value="ALL">All statuses</option><option value="anomalie_confirmee">Confirmed</option><option value="anomalie_candidate">Candidate</option>
        </select>
        <select value={prio} onChange={(e) => setPrio(e.target.value)}>
          <option value="ALL">All priorities</option><option value="1">P1 · Confirmed</option><option value="2">P2 · STL + Z pair</option><option value="3">P3 · Single signal</option>
        </select>
        <span className="m2-muted">{rows.length} months · click a row for the evidence</span>
      </div>
      {!rows.length ? <div className="m2-empty">No months match these filters.</div> : (
        <div className="m2-table-wrap"><table className="m2-table">
          <thead><tr><th>Month</th><th>Series</th><th>Status</th><th>Flagged by</th><th>Evidence</th><th>STL z</th><th>Robust Z</th><th>Notes</th></tr></thead>
          <tbody>{rows.map((r) => {
            const key = `${r.type_serie}|${r.month}`;
            return (
              <Fragment key={key}>
                <tr className="m2-click" onClick={() => setOpen(open === key ? null : key)}>
                  <td>{r.month}</td><td>{seriesLabel(r.type_serie)}</td>
                  <td><Pill status={r.final_status} priority={r.priority_level} /></td>
                  <td>{detNames(r.flagging_detectors)}</td>
                  <td>{COVERAGE[r.evidence_coverage ?? ''] ?? '—'}</td>
                  <td className="num">{fmt(r.stl_z)}</td><td className="num">{fmt(r.z_robust_value)}</td>
                  <td>{warnings(r.warnings)}</td>
                </tr>
                {open === key && (
                  <tr className="m2-detail"><td colSpan={8}><dl>
                    <dt>Reason</dt><dd>{r.final_status === 'anomalie_confirmee'
                      ? 'Isolation Forest and at least one residual detector flag this month. Statistical agreement, not proof of a real anomaly.'
                      : candidateLabel(r.candidate_type)}</dd>
                    <dt>Judged by</dt><dd>{detNames(r.available_detectors)}</dd>
                    <dt>Unavailable</dt><dd>{detNames(r.unavailable_detectors)}</dd>
                    <dt>Detectors disagree</dt><dd>{r.detectors_disagree ? 'Yes — at least one available detector does not flag this month' : 'No'}</dd>
                    <dt>Isolation Forest margin</dt><dd>{r.if_margin === null ? '—' : `${fmt(r.if_margin, 3)} above its threshold`}</dd>
                    <dt>STL alert level</dt><dd>{r.stl_alert_level ?? '—'}</dd>
                  </dl></td></tr>
                )}
              </Fragment>
            );
          })}</tbody>
        </table></div>
      )}
    </Panel>
  );
}

/* ------------------------------------------------------------- detectors */
function DetectorsTab({ series, overview }: { series: SeriesName; overview: Overview }) {
  const perf = useQuery({ queryKey: ['m2', 'performance'], queryFn: () => api<Perf>('/m2/performance') });
  const sens = useQuery({ queryKey: ['m2', 'val', 'sensibilite_seuils'], queryFn: () => api<Table>('/m2/validation/sensibilite_seuils') });
  const agree = useQuery({ queryKey: ['m2', 'val', 'accords_detecteurs'], queryFn: () => api<Table>('/m2/validation/accords_detecteurs') });
  const label = seriesLabel(series);
  const mine = (v: string | number | null | undefined) => en(v) === label;

  const ifRows = (perf.data?.isolation_forest ?? []).filter((r) => r.series === series && r.c === 0.05);
  const stlRows = (perf.data?.stl ?? []).filter((r) => r.series === series && r.alert_rule === 'medium_or_strong');
  const pct = (x: number) => `${(x * 100).toFixed(0)}%`;

  return (
    <>
      <div className="m2-grid-3">
        <Panel className="m2-card"><h4>Isolation Forest</h4>
          <p>Multivariate model on the relative forecast residual, trained walk-forward (each month uses earlier months only). Flags about the top 5% of scores.</p>
          <dl><dt>Family</dt><dd>Independent of the other two</dd><dt>Consumption</dt><dd>2011-04 → 2022-03 (71 months)</dd><dt>Production</dt><dd>150 evaluated months</dd></dl></Panel>
        <Panel className="m2-card"><h4>Robust STL</h4>
          <p>Seasonal-trend decomposition of the series; the residual is scored with a robust z (median / MAD). Flags |z| above 2.</p>
          <dl><dt>Family</dt><dd>Residual + MAD</dd><dt>Alert levels</dt><dd>medium |z|&gt;2, strong |z|&gt;3</dd></dl></Panel>
        <Panel className="m2-card"><h4>Robust Z</h4>
          <p>Robust z-score of the residual from a moving expectation. Flags |z| above 3.5. Delivered as Excel outputs, without source code or run metadata.</p>
          <dl><dt>Family</dt><dd>Residual + MAD (same as STL)</dd><dt>Coverage</dt><dd>Longest history of the three</dd></dl></Panel>
      </div>

      <Panel title="Fusion rule">
        <div className="m2-rule">
          <span className="m2-pill confirmed">Confirmed</span><span>Isolation Forest flags and at least one other detector flags.</span>
          <span className="m2-pill p2">Candidate · pair</span><span>STL and Z both flag, Isolation Forest is silent or unavailable.</span>
          <span className="m2-pill p3">Candidate · single</span><span>Only one detector flags the month.</span>
          <span className="m2-pill none">No anomaly detected</span><span>No available detector flags. Unavailable detectors are never counted as “no”.</span>
        </div>
        <p className="m2-muted" style={{ marginTop: 10 }}>{overview.caveats[1]} {overview.caveats[2]}</p>
      </Panel>

      <Panel title={`Detector self-tests on injected anomalies · ${label}`}>
        {perf.isPending ? <Loading /> : perf.error ? <ErrorState error={perf.error} /> : (
          <>
            <div className="m2-grid-2">
              <div><strong className="m2-muted">Isolation Forest (budget 5%)</strong>
                <div className="m2-table-wrap"><table className="m2-table"><thead><tr><th>Injected</th><th>Recall</th><th>Precision</th><th>F1</th><th>False alarms</th></tr></thead>
                  <tbody>{ifRows.map((r) => <tr key={`${r.injected_sign}${r.magnitude_pct}`}><td>{r.injected_sign}{r.magnitude_pct}%</td><td className="num">{pct(r.recall)}</td><td className="num">{pct(r.precision)}</td><td className="num">{fmt(r.f1)}</td><td className="num">{pct(r.false_alarm_rate)}</td></tr>)}</tbody></table></div></div>
              <div><strong className="m2-muted">Robust STL (|z| &gt; 2)</strong>
                <div className="m2-table-wrap"><table className="m2-table"><thead><tr><th>Injected</th><th>Recall</th><th>Precision</th><th>F1</th><th>False alerts</th></tr></thead>
                  <tbody>{stlRows.map((r) => <tr key={r.magnitude_pct}><td>+{r.magnitude_pct}%</td><td className="num">{pct(r.recall)}</td><td className="num">{pct(r.precision)}</td><td className="num">{fmt(r.f1)}</td><td className="num">{pct(r.false_alert_rate)}</td></tr>)}</tbody></table></div></div>
            </div>
            <Notice tone="info">{perf.data?.note}</Notice>
          </>
        )}
      </Panel>

      <div className="m2-grid-2">
        <Panel title="Stability to threshold choices">
          {sens.isPending ? <Loading /> : sens.error ? <ErrorState error={sens.error} /> : (
            <div className="m2-table-wrap"><table className="m2-table"><thead><tr><th>Variant</th><th>Confirmed</th><th>Candidates</th><th>Overlap with base</th></tr></thead>
              <tbody>{sens.data?.items.filter((r) => mine(r.type_serie)).map((r) => (
                <tr key={String(r.variante)}><td>{en(r.variante as string)}</td><td className="num">{r.confirmees}</td><td className="num">{r.candidates}</td><td className="num">{en(r['jaccard_vs_base_(confirmees+candidates)'])}</td></tr>))}</tbody></table></div>
          )}
          <p className="m2-muted">The number of candidates depends mostly on the STL threshold. Overlap is the Jaccard index with the base variant.</p>
        </Panel>
        <Panel title="Agreement between detectors">
          {agree.isPending ? <Loading /> : agree.error ? <ErrorState error={agree.error} /> : (
            <div className="m2-table-wrap"><table className="m2-table"><thead><tr><th>Pair</th><th>Months</th><th>Both flag</th><th>Jaccard</th><th>κ</th></tr></thead>
              <tbody>{agree.data?.items.filter((r) => mine(r.type_serie)).map((r) => (
                <tr key={String(r.paire)}><td>{en(r.paire as string)}</td><td className="num">{r.n_mois}</td><td className="num">{r.les_deux}</td><td className="num">{en(r.jaccard)}</td><td className="num">{en(r.kappa)}</td></tr>))}</tbody></table></div>
          )}
          <p className="m2-muted">Low to moderate agreement: the detectors capture different things, or noise. Without labelled anomalies this cannot be resolved.</p>
        </Panel>
      </div>
    </>
  );
}
