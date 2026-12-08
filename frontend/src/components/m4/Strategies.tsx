import { CheckCircle2, MessageSquareWarning, XCircle } from 'lucide-react';
import { useEffect, useState } from 'react';
import { Panel } from '../UI';
import { m4Post } from '../../lib/m4';
import type { Decision, OperationalHeadline, StrategyDetail, StrategyHeadline, StrategySummary } from '../../types-m4';
import { CapacityChart, EmissionsCostChart, GenerationChart, SharesChart } from './M4Charts';
import { Busy, DataBadge, Empty, ErrorBox, Loader, Notice, StatusPill, Table, fmt, useM4, useM4Refresh } from './common';

const isOp = (h: StrategyHeadline | OperationalHeadline | null | undefined): h is OperationalHeadline => !!h && (h as OperationalHeadline).kind === 'operational';

function Headline({ h }: { h: StrategyHeadline | OperationalHeadline | null }) {
  if (!h) return <small>—</small>;
  return isOp(h)
    ? <small>Cost {fmt.num(h.operating_cost_musd, 1)} MUSD · unserved {fmt.num(h.unserved_gwh, 1)} GWh · gas {fmt.num(h.gas_gwh)} GWh</small>
    : <small>NPV {fmt.num(h.total_cost_npv_musd)} MUSD · CO₂ {fmt.num(h.total_emissions_mt, 1)} Mt · RE {fmt.pct(h.renewable_share_final_year)}</small>;
}

export function Strategies({ requestId, onClearRequest }: { requestId: string | null; onClearRequest: () => void }) {
  const [filter, setFilter] = useState('');
  const [selected, setSelected] = useState<string | null>(null);
  const route = `/strategies?${new URLSearchParams({ ...(requestId ? { request_id: requestId } : {}), ...(filter ? { status: filter } : {}) })}`;
  const list = useM4<StrategySummary[]>(route);
  const reference = useM4<StrategyDetail | null>('/strategies/reference');
  const items = (list.data ?? []).filter((s) => s.status !== 'infeasible' || filter === 'infeasible');

  useEffect(() => { if (!selected && items.length) setSelected(items[0].id); }, [items, selected]);

  return (
    <div className="m4-strategies">
      <aside className="m4-side m4-strategy-sidebar" aria-labelledby="m4-strategy-list-title">
        <h4 id="m4-strategy-list-title">Strategies</h4>
        {requestId && <button className="m4-btn m4-btn-small" onClick={onClearRequest}>Showing one request — show all</button>}
        <select aria-label="Filter by status" value={filter} onChange={(e) => setFilter(e.target.value)}>
          <option value="">All statuses</option>
          {['pending_review', 'approved', 'rejected', 'revision_requested', 'superseded', 'duplicate', 'infeasible'].map((s) => <option key={s} value={s}>{fmt.label(s)}</option>)}
        </select>
        <div className="m4-strategy-list">
          {reference.data && <div className="m4-ref">Planning reference: <strong>{reference.data.name}</strong> v{reference.data.version}</div>}
          {list.isLoading && <small>Loading…</small>}
          {items.length === 0 && !list.isLoading && <small>No strategies yet. Run the planning agent to generate some.</small>}
          {items.map((s) => (
            <button key={s.id} className={`m4-list-btn ${selected === s.id ? 'on' : ''}`} aria-current={selected === s.id} onClick={() => setSelected(s.id)}>
              <strong>{s.name} <small>v{s.version}</small></strong>
              <span className="m4-row"><StatusPill status={s.status} />{s.recommended && <span className="m4-tag">recommended</span>}{s.is_reference && <span className="m4-tag">reference</span>}</span>
              <Headline h={s.headline} />
            </button>
          ))}
        </div>
      </aside>
      <div key={selected} className="m4-strategy-report" role="region" aria-label="Strategy report" tabIndex={0}>
        {list.error ? <ErrorBox error={list.error} /> : selected ? <StrategyView id={selected} /> : <Empty title="Select a strategy" />}
      </div>
    </div>
  );
}

function StrategyView({ id }: { id: string }) {
  const refresh = useM4Refresh();
  const q = useM4<StrategyDetail>(`/strategies/${id}`);
  const [comment, setComment] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  useEffect(() => { setComment(''); setError(null); }, [id]);
  if (q.error) return <ErrorBox error={q.error} />;
  if (!q.data) return <Loader />;
  const s = q.data;
  const rep = s.report;
  const annual = s.run?.annual ?? [];

  const decide = async (kind: 'approve' | 'reject' | 'request-revision') => {
    setBusy(true); setError(null);
    try {
      const body = kind === 'reject' ? { reason: comment } : { comment };
      await m4Post(`/strategies/${id}/${kind}`, body);
      setComment(''); refresh('/strategies'); refresh('/agent'); refresh('/decisions');
    } catch (e) { setError(e); } finally { setBusy(false); }
  };

  return (
    <div className="m4-stack">
      <Panel title={`${s.name} — version ${s.version}`} action={<span className="m4-row"><StatusPill status={s.status} /><DataBadge status={s.data_status} /></span>}>
        <p className="m4-note">{s.strategic_objective}</p>
        {s.recommended && <Notice tone="ok">Recommended by the agent under the priorities stated in the request.</Notice>}
        {s.selected_by_requester && <Notice tone="info">Marked as your preferred option.</Notice>}
        {s.duplicate_of && <Notice tone="info">Identical in outcome to “{s.duplicate_of}”: kept for transparency, not submitted for review.</Notice>}
        {rep && <p className="m4-note"><strong>Approach:</strong> {rep.approach}</p>}
        {rep?.headline && !isOp(rep.headline) && (
          <div className="m4-metrics">
            <div className="m4-metric"><span>Cost (NPV)</span><strong>{fmt.num(rep.headline.total_cost_npv_musd)} MUSD</strong></div>
            <div className="m4-metric"><span>Investment</span><strong>{fmt.num(rep.headline.total_investment_musd)} MUSD</strong></div>
            <div className="m4-metric"><span>Emissions</span><strong>{fmt.num(rep.headline.total_emissions_mt, 1)} Mt</strong></div>
            <div className="m4-metric"><span>Renewables (final)</span><strong>{fmt.pct(rep.headline.renewable_share_final_year)}</strong></div>
            <div className="m4-metric"><span>Gas (final)</span><strong>{fmt.pct(rep.headline.gas_share_final_year)}</strong></div>
            <div className="m4-metric"><span>Min. reserve</span><strong>{fmt.pct(rep.headline.min_reserve_margin)}</strong></div>
          </div>
        )}
        {rep?.headline && isOp(rep.headline) && (
          <div className="m4-metrics">
            <div className="m4-metric"><span>Operating cost</span><strong>{fmt.num(rep.headline.operating_cost_musd, 1)} MUSD</strong></div>
            <div className="m4-metric"><span>Unserved</span><strong>{fmt.num(rep.headline.unserved_gwh, 1)} GWh</strong></div>
            <div className="m4-metric"><span>Gas</span><strong>{fmt.num(rep.headline.gas_gwh)} GWh</strong></div>
            <div className="m4-metric"><span>Imports</span><strong>{fmt.num(rep.headline.imports_gwh)} GWh</strong></div>
            <div className="m4-metric"><span>Emissions</span><strong>{fmt.num(rep.headline.emissions_mt, 2)} Mt</strong></div>
            <div className="m4-metric"><span>Min. reserve</span><strong>{fmt.pct(rep.headline.min_reserve_margin)}</strong></div>
          </div>
        )}
      </Panel>

      {s.explanation && (
        <Panel title={`Explanation (${s.explanation.source})`}>
          <p className="m4-note"><strong>What:</strong> {s.explanation.what}</p>
          <p className="m4-note"><strong>Why:</strong> {s.explanation.why}</p>
          <p className="m4-note"><strong>When:</strong> {s.explanation.when}</p>
          {s.explanation.tradeoffs.length > 0 && <ul className="m4-list">{s.explanation.tradeoffs.map((t, i) => <li key={i}>{t}</li>)}</ul>}
        </Panel>
      )}

      {rep && (
        <Panel title="Advantages, drawbacks and risks">
          <div className="m4-grid-3">
            <div><strong className="m4-small-title">Advantages</strong><ul className="m4-list">{rep.advantages.map((x, i) => <li key={i}>{x}</li>)}</ul></div>
            <div><strong className="m4-small-title">Drawbacks</strong><ul className="m4-list">{rep.disadvantages.map((x, i) => <li key={i}>{x}</li>)}</ul></div>
            <div><strong className="m4-small-title">Risks</strong><ul className="m4-list">{rep.risks.map((x, i) => <li key={i}>{x}</li>)}</ul></div>
          </div>
        </Panel>
      )}

      {rep?.roadmap && rep.roadmap.length > 0 && (
        <Panel title="Roadmap">
          <Table head={['Year', 'Actions', 'Invest. MUSD', 'RE', 'Gas', 'CO₂ Mt', 'Reserve']}
            rows={rep.roadmap.map((r) => [r.year, <ul key="a" className="m4-list m4-left">{r.actions.map((a, i) => <li key={i}>{a}</li>)}</ul>, fmt.num(r.investment_musd), fmt.pct(r.renewable_share), fmt.pct(r.gas_share), fmt.num(r.emissions_mt, 2), fmt.pct(r.reserve_margin)])} />
        </Panel>
      )}
      {rep?.schedule && rep.schedule.length > 0 && (
        <Panel title="Operating schedule">
          <Table head={['Period', 'Actions', 'Cost MUSD', 'Reserve', 'Unserved GWh']}
            rows={rep.schedule.map((r) => [r.period, <ul key="a" className="m4-list m4-left">{r.actions.map((a, i) => <li key={i}>{a}</li>)}</ul>, fmt.num(r.operating_cost_musd, 1), fmt.pct(r.reserve_margin), fmt.num(r.unserved_gwh, 2)])} />
        </Panel>
      )}
      {annual.length > 0 && (
        <div className="m4-grid-2">
          <Panel title="Electricity supply (GWh)"><GenerationChart annual={annual} /></Panel>
          <Panel title="Installed capacity (MW)"><CapacityChart annual={annual} /></Panel>
          <Panel title="Shares of supply"><SharesChart annual={annual} /></Panel>
          <Panel title="Emissions, investment and cost"><EmissionsCostChart annual={annual} /></Panel>
        </div>
      )}
      {s.versions.length > 1 && <Panel title="Versions"><div className="m4-chips">{s.versions.map((v) => <span key={v.id} className="m4-chip">v{v.version} · {fmt.label(v.status)}</span>)}</div></Panel>}

      <Panel title="Review decision">
        {s.status === 'pending_review' ? (
          <>
            <p className="m4-note">Approving makes this the planning reference (decision support only: nothing is executed automatically). Rejections and revision requests need a reason.</p>
            <textarea rows={2} placeholder="Comment or reason" value={comment} onChange={(e) => setComment(e.target.value)} />
            {error !== null && <ErrorBox error={error} />}
            {busy && <Busy>Saving decision…</Busy>}
            <div className="m4-actions">
              <button className="m4-btn m4-btn-primary" disabled={busy} onClick={() => decide('approve')}><CheckCircle2 size={15} /> Approve</button>
              <button className="m4-btn" disabled={busy || comment.trim().length < 5} onClick={() => decide('request-revision')}><MessageSquareWarning size={15} /> Request revision</button>
              <button className="m4-btn m4-btn-danger" disabled={busy || comment.trim().length < 5} onClick={() => decide('reject')}><XCircle size={15} /> Reject</button>
            </div>
          </>
        ) : <p className="m4-note">This strategy is “{fmt.label(s.status)}” and can no longer be reviewed.</p>}
        {s.decisions.length > 0 && <DecisionTable rows={s.decisions} />}
      </Panel>
    </div>
  );
}

export function DecisionTable({ rows }: { rows: Decision[] }) {
  return <Table head={['When', 'Strategy', 'Decision', 'By', 'Comment']} numericFrom={9}
    rows={rows.map((d) => [fmt.date(d.created_at), `${d.strategy_name ?? d.strategy_id} v${d.strategy_version}`, <StatusPill status={d.decision} key="d" />, d.admin_email, d.comment || '—'])} />;
}
