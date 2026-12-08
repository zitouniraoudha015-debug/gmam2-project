import { ArrowUp, CheckCircle2, History, Plus, ShieldCheck, User as UserIcon, X } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { Panel } from '../UI';
import AssistantIcon from '../assistant/AssistantIcon';
import AssistantMarkdown from '../assistant/AssistantMarkdown';
import { m4Get, m4Post, m4Stream } from '../../lib/m4';
import type { PlanningProgress } from '../../lib/m4';
import type { ChatMessage, DecisionReport, Formulation, FormulationValidation, PlanningRequest, Question, StrategySummary } from '../../types-m4';
import { DataBadge, ErrorBox, Loader, Notice, StatusPill, Table, fmt, useM4, useM4Refresh } from './common';

const EXAMPLES = [
  { label: 'Cut emissions by 2035', prompt: 'Plan a 25% cut in electricity-sector CO2 emissions by 2035 while keeping costs low.' },
  { label: 'Test a gas outage', prompt: 'Minimize operating costs for the next 3 months with 500 MW of gas capacity unavailable and a 10% reserve margin.' },
];

const PROGRESS_LABELS: Record<string, string> = {
  understand_request: 'Interpreting your request',
  check_completeness: 'Checking objectives and constraints',
  investigate_data: 'Checking demand, benchmark, and reference data',
  ask_clarification: 'Preparing clarification questions',
  build_scenario: 'Building the scenario',
  formulate_problem: 'Formulating the optimization problem',
  validate_formulation: 'Checking feasibility',
  simulate_baseline: 'Simulating the baseline',
  optimize_strategies: 'Optimizing strategies with HiGHS',
  validate_results: 'Validating the results',
  analyze_tradeoffs: 'Comparing trade-offs',
  explain_strategies: 'Explaining the strategies',
  build_decision_report: 'Writing the decision report',
};

export function PlanningAgent({ onOpenStrategies }: { onOpenStrategies: (requestId: string) => void }) {
  const refresh = useM4Refresh();
  const list = useM4<PlanningRequest[]>('/agent/requests');
  const [requestId, setRequestId] = useState<string | null>(null);
  const [req, setReq] = useState<PlanningRequest | null>(null);
  const [strategies, setStrategies] = useState<StrategySummary[]>([]);
  const [historyOpen, setHistoryOpen] = useState(() => !window.matchMedia('(max-width: 900px)').matches);
  const [loadingReq, setLoadingReq] = useState(false);
  const [working, setWorking] = useState<{ label: string; outgoing?: string; replies: string[] } | null>(null);
  const [error, setError] = useState<unknown>(null);
  const [text, setText] = useState('');
  const transcript = useRef<HTMLDivElement>(null);
  const historyToggle = useRef<HTMLButtonElement>(null);
  const composer = useRef<HTMLTextAreaElement>(null);
  const running = useRef(false);
  const busy = working !== null;

  useEffect(() => {
    const node = transcript.current;
    if (node) node.scrollTop = node.scrollHeight;
  }, [req, working?.outgoing, working?.replies, busy]);

  const nStrategies = req?.strategy_ids?.length ?? 0;
  useEffect(() => {
    if (!req?.id || nStrategies === 0) { setStrategies([]); return; }
    let active = true;
    m4Get<StrategySummary[]>(`/strategies?request_id=${req.id}`)
      .then((rows) => { if (active) setStrategies(rows); })
      .catch(() => { if (active) setStrategies([]); });
    return () => { active = false; };
  }, [req?.id, nStrategies, req?.user_selection?.strategy_id]);

  const openRequest = async (id: string | null) => {
    if (running.current) return;
    if (window.matchMedia('(max-width: 900px)').matches) setHistoryOpen(false);
    setRequestId(id);
    setReq(null);
    setStrategies([]);
    setError(null);
    setText('');
    if (!id) {
      composer.current?.focus({ preventScroll: true });
      return;
    }
    running.current = true;
    setLoadingReq(true);
    try { setReq(await m4Get<PlanningRequest>(`/agent/requests/${id}`)); }
    catch (e) { setError(e); }
    finally { running.current = false; setLoadingReq(false); }
  };

  const run = async (
    label: string,
    job: (onProgress: (event: PlanningProgress) => void) => Promise<PlanningRequest>,
    outgoing?: string,
  ) => {
    if (running.current) return;
    running.current = true;
    setWorking({ label, outgoing, replies: [] });
    setError(null);
    try {
      const result = await job((event) => {
        setWorking((current) => current && (event.type === 'progress'
          ? { ...current, label: PROGRESS_LABELS[event.node] ?? 'Working on your request' }
          : { ...current, replies: [...current.replies, event.text] }));
      });
      setReq(result);
      setRequestId(result.id);
      if (outgoing) setText('');
      refresh('/agent');
      refresh('/strategies');
    } catch (e) {
      setError(e);
    } finally {
      running.current = false;
      setWorking(null);
    }
  };

  const send = (message: string | null, answers?: Record<string, unknown>) => run('Submitting your request', (emit) => (
    req
      ? m4Stream(`/agent/requests/${req.id}/message/stream`, { message, answers }, emit)
      : m4Stream('/agent/requests/stream', { message }, emit)
  ), message ?? undefined);
  const approve = (ok: boolean, comment: string) => req && run('Recording your formulation decision',
    (emit) => m4Stream(`/agent/requests/${req.id}/approve/stream`, { approve: ok, comment }, emit));
  const select = (strategyId: string) => req && run('Saving your preferred strategy',
    () => m4Post<PlanningRequest>(`/agent/requests/${req.id}/select`, { strategy_id: strategyId }));

  const canWrite = req ? !['optimizing', 'approved'].includes(req.status) : !requestId;
  const submit = () => {
    if (canWrite && !loadingReq && text.trim()) void send(text.trim());
  };
  const chooseExample = (prompt: string) => {
    setText(prompt);
    composer.current?.focus({ preventScroll: true });
  };

  return (
    <div className={`m4-agent ${historyOpen ? 'with-history' : ''}`}>
      {historyOpen && (
        <aside className="m4-side m4-agent-history" id="m4-agent-history" aria-label="Planning requests">
          <div className="m4-row-between">
            <h4>Planning requests</h4>
            <button type="button" className="m4-btn m4-btn-small m4-history-close" aria-label="Close planning request history" onClick={() => { setHistoryOpen(false); historyToggle.current?.focus(); }}><X size={15} /></button>
          </div>
          <div className="m4-agent-history-list">
            {list.isLoading && <small>Loading…</small>}
            {list.data?.length === 0 && <small>No requests yet.</small>}
            {list.data?.map((r) => (
              <button key={r.id} className={`m4-list-btn ${r.id === requestId ? 'on' : ''}`}
                aria-current={r.id === requestId} disabled={busy || loadingReq} onClick={() => void openRequest(r.id)}>
                <strong>{r.title}</strong><span className="m4-row-between"><StatusPill status={r.status} /><small>{fmt.date(r.updated_at).split(',')[0]}</small></span>
              </button>
            ))}
          </div>
        </aside>
      )}

      <div className="m4-conversation">
        <header className="m4-agent-toolbar">
          <div className="m4-row">
            <AssistantIcon size={26} />
            <strong>Planning Agent</strong>
            {req && <StatusPill status={req.status} />}
          </div>
          <div className="m4-actions">
            <button type="button" className="m4-btn m4-btn-small" ref={historyToggle} aria-expanded={historyOpen} aria-controls={historyOpen ? 'm4-agent-history' : undefined} onClick={() => setHistoryOpen(!historyOpen)}><History size={14} /> History</button>
            <button type="button" className="m4-btn m4-btn-small" disabled={busy || loadingReq} onClick={() => void openRequest(null)}><Plus size={14} /> New</button>
          </div>
        </header>

        <div className="m4-agent-transcript m4-stack" ref={transcript} aria-label="Planning conversation">
          {loadingReq ? <Loader /> : req ? (
            <>
              <div className="m4-row">
                {req.problem_type && <span className="m4-tag">{req.problem_type === 'operational' ? 'Operational (MILP)' : 'Long-term planning (LP)'}</span>}
                {req.investigation && <DataBadge status={req.investigation.data_status} />}
              </div>
              {!!(req.understanding || req.investigation || req.llm_usage?.calls || req.warnings?.length) && <RequestDetails req={req} />}
              {req.messages?.map((m, k) => (
                <Message key={`${req.id}:${k}`} m={m} req={req} last={k === (req.messages?.length ?? 0) - 1} busy={busy} onAnswer={(a) => send(null, a)} onApprove={approve}
                  strategies={strategies} onSelect={select} onOpenStrategies={onOpenStrategies} />
              ))}
              {!busy && req.status === 'pending_review' && <Notice tone="ok">Strategies are ready for review{req.user_selection ? ` · Preferred option: “${req.user_selection.strategy_name}”` : ''}. Review them in the Strategies tab.</Notice>}
              {!busy && req.status === 'revision_requested' && req.admin_feedback && <Notice tone="warn">Revision requested. “{req.admin_feedback.comment}” Describe your changes to generate a new formulation.</Notice>}
            </>
          ) : !busy && !requestId && (
            <div className="m4-agent-welcome">
              <h3>What would you like to plan?</h3>
              <p>Describe a planning goal or an operating constraint. Review the formulation before the agent runs the optimizer.</p>
              <div className="m4-examples">
                {EXAMPLES.map(({ label, prompt }) => <button type="button" key={label} className="m4-example" onClick={() => chooseExample(prompt)}>{label}</button>)}
              </div>
            </div>
          )}
          {working?.outgoing && (
            <div className="m4-msg mine">
              <div className="m4-avatar user"><UserIcon size={15} /></div>
              <div className="m4-msg-body"><div className="m4-bubble">{working.outgoing}</div></div>
            </div>
          )}
          {working && (
            <div className="m4-msg">
              <div className="m4-avatar assistant"><AssistantIcon size={30} /></div>
              <div className="m4-msg-body">
                {working.replies.map((reply, i) => <div key={i} className="m4-bubble m4-markdown"><AssistantMarkdown content={reply} /></div>)}
                <div className="m4-bubble m4-thinking" role="status">
                  <span className="assistant-typing" aria-hidden="true"><span /><span /><span /></span>
                  <span>{working.label}</span>
                </div>
              </div>
            </div>
          )}
          {error !== null && <ErrorBox error={error} />}
        </div>

        {canWrite && (
          <form className="m4-compose" onSubmit={(e) => { e.preventDefault(); submit(); }}>
            <textarea ref={composer} aria-label="Message to the planning agent" rows={2} value={text} readOnly={busy || loadingReq} onChange={(e) => setText(e.target.value)}
              placeholder={req ? 'Answer a question or change a constraint…' : 'Describe your planning objectives and constraints…'}
              enterKeyHint="send"
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) {
                  e.preventDefault();
                  submit();
                }
              }} />
            <button type="submit" className="chat-send" disabled={busy || loadingReq || !text.trim()} aria-label="Send planning message">
              <ArrowUp size={20} strokeWidth={2.5} aria-hidden="true" />
            </button>
          </form>
        )}
      </div>
    </div>
  );
}

function RequestDetails({ req }: { req: PlanningRequest }) {
  return (
    <details className="m4-agent-details">
      <summary>Request details</summary>
      {req.understanding && (
        <Panel title="Understanding">
          <p className="m4-note"><strong>{req.understanding.problem_type_label}</strong> · {req.understanding.time_horizon}</p>
          {([['Objectives', req.understanding.objectives], ['Constraints', req.understanding.constraints], ['Resources', req.understanding.resources], ['Missing', req.understanding.missing_information]] as [string, string[]][])
            .filter(([, values]) => values?.length).map(([label, values]) => <div key={label}><strong className="m4-small-title">{label}</strong><ul className="m4-list">{values.map((value, i) => <li key={i}>{value}</li>)}</ul></div>)}
        </Panel>
      )}
      {req.investigation && (
        <Panel title="Investigation" action={<small>{req.investigation.planner}</small>}>
          <ul className="m4-list">{req.investigation.findings.map((f, i) => <li key={i}>{f}</li>)}</ul>
          {req.investigation.missing_information.length > 0 && <Notice tone="warn">{req.investigation.missing_information.join(' ')}</Notice>}
          <div className="m4-chips">{req.investigation.tool_calls.map((c, i) => <span key={i} className={`m4-chip ${c.status === 'ok' ? '' : 'bad'}`}>{c.tool}</span>)}</div>
        </Panel>
      )}
      {!!req.llm_usage?.calls && <p className="m4-note">{req.llm_usage.successful}/{req.llm_usage.calls} model calls · {fmt.num(req.llm_usage.total_tokens)} tokens · {req.llm_usage.models.join(', ') || '—'}</p>}
      {!!req.warnings?.length && <Notice tone="warn">{req.warnings.join(' ')}</Notice>}
    </details>
  );
}

function Message({ m, req, last, busy, onAnswer, onApprove, strategies, onSelect, onOpenStrategies }: {
  m: ChatMessage; req: PlanningRequest; last: boolean; busy: boolean; onAnswer: (a: Record<string, unknown>) => void;
  onApprove: (ok: boolean, c: string) => void; strategies: StrategySummary[]; onSelect: (id: string) => void; onOpenStrategies: (id: string) => void;
}) {
  const mine = m.role === 'user';
  const Icon = m.role === 'admin' ? ShieldCheck : UserIcon;
  return (
    <div className={`m4-msg ${mine ? 'mine' : ''}`}>
      <div className={`m4-avatar ${m.role}`}>{m.role === 'assistant' ? <AssistantIcon size={30} /> : <Icon size={15} />}</div>
      <div className="m4-msg-body">
        {m.role === 'assistant'
          ? <div className="m4-bubble m4-markdown"><AssistantMarkdown content={m.content} /></div>
          : <div className="m4-bubble">{m.content}</div>}
        <small>{m.role} · {fmt.date(m.at)}</small>
        {m.kind === 'questions' && last && req.status === 'needs_clarification' && <Questions questions={(m.data?.questions as Question[]) ?? []} busy={busy} onSubmit={onAnswer} />}
        {m.kind === 'formulation' && <FormulationView data={m.data as unknown as FormulationData} canApprove={last && req.status === 'awaiting_approval'} busy={busy} onApprove={onApprove} />}
        {m.kind === 'results' && <Results rows={(m.data?.tradeoffs as { table: Record<string, unknown>[] })?.table ?? []} req={req} onOpenStrategies={onOpenStrategies} />}
        {m.kind === 'results' && !!m.data?.report && (
          <DecisionReportView report={m.data.report as DecisionReport} strategies={strategies} selection={req.user_selection}
            canSelect={['pending_review', 'approved'].includes(req.status) && last} busy={busy} onSelect={onSelect} />
        )}
        {m.kind === 'infeasible' && <Infeasible data={m.data as { diagnostics?: { summary: string; violations: { title: string; total_shortfall: number; unit: string; years: number[] }[] } }} />}
      </div>
    </div>
  );
}

function Questions({ questions, busy, onSubmit }: { questions: Question[]; busy: boolean; onSubmit: (a: Record<string, unknown>) => void }) {
  const [values, setValues] = useState<Record<string, string | string[]>>({});
  const [err, setErr] = useState<string | null>(null);
  const submit = () => {
    const out: Record<string, unknown> = {};
    for (const q of questions) {
      const v = values[q.id];
      if (q.type === 'multi_select') { if (!v || (v as string[]).length === 0) return setErr('Select at least one objective.'); out[q.id] = v; }
      else if (q.type === 'single_select' && q.options?.some((o) => o.value === v)) out[q.id] = v;
      else if (q.type === 'single_select' && !q.allow_number) return setErr(`Choose an option: ${q.question}`);
      else {
        const s = String(v ?? '').trim();
        if (!s) return setErr(`Answer: ${q.question}`);
        if (['budget_total_musd', 'gas_limit_gwh'].includes(q.id) && ['unlimited', 'none'].includes(s.toLowerCase())) out[q.id] = s.toLowerCase();
        else if (q.type === 'single_select' && Number.isNaN(Number(s.replace('%', '')))) return setErr(`“${s}” is not a valid percentage.`);
        else if (q.type === 'single_select') out[q.id] = Number(s.replace('%', ''));
        else if (s === 'accept') out[q.id] = 'accept';
        else if (Number.isNaN(Number(s)) || Number(s) < 0) return setErr(`“${s}” is not a valid non-negative number.`);
        else out[q.id] = Number(s);
      }
    }
    setErr(null); onSubmit(out);
  };
  return (
    <div className="m4-card">
      {questions.map((q) => (
        <div key={q.id} className="m4-question">
          <strong>{q.question}</strong>
          {q.why && <small>{q.why}</small>}
          {q.context && <div className="m4-context">{q.context}</div>}
          {q.type === 'multi_select' ? q.options?.map((o) => (
            <label key={o.value} className="m4-check"><input type="checkbox" checked={((values[q.id] as string[]) ?? []).includes(o.value)}
              onChange={(e) => { const cur = new Set((values[q.id] as string[]) ?? []); if (e.target.checked) cur.add(o.value); else cur.delete(o.value); setValues({ ...values, [q.id]: [...cur] }); }} /> {o.label}</label>
          )) : q.type === 'single_select' ? (
            <>
              {q.options?.map((o) => <label key={o.value} className="m4-check"><input type="radio" name={q.id} checked={values[q.id] === o.value} onChange={() => setValues({ ...values, [q.id]: o.value })} /> {o.label}</label>)}
              {q.allow_number && <div className="m4-row"><input aria-label={`${q.question} (custom value)`} className="m4-narrow" placeholder="e.g. 8"
                value={q.options?.some((o) => o.value === values[q.id]) ? '' : ((values[q.id] as string) ?? '')} onChange={(e) => setValues({ ...values, [q.id]: e.target.value })} /><small>{q.unit}</small></div>}
            </>
          ) : (
            <div className="m4-row">
              <input aria-label={q.question} className="m4-narrow" value={(values[q.id] as string) ?? ''} placeholder={q.unit} onChange={(e) => setValues({ ...values, [q.id]: e.target.value })} />
              <small>{q.unit}</small>
              {q.proposed_value !== undefined && q.proposed_value !== null && (
                <button type="button" className="m4-btn m4-btn-small" onClick={() => setValues({ ...values, [q.id]: 'accept' })}>Accept proposal: {q.proposed_value}{q.proposal_source ? ` (${q.proposal_source})` : ''}</button>)}
            </div>
          )}
        </div>
      ))}
      {err && <Notice tone="error">{err}</Notice>}
      <button className="m4-btn m4-btn-primary" disabled={busy} onClick={submit}>Submit answers</button>
    </div>
  );
}

interface FormulationData { formulation: Formulation; strategy_plan: PlanningRequest['strategy_plan']; assumptions: string[]; notes: string[]; validation?: FormulationValidation }

function FormulationView({ data, canApprove, busy, onApprove }: { data: FormulationData; canApprove: boolean; busy: boolean; onApprove: (ok: boolean, c: string) => void }) {
  const [comment, setComment] = useState('');
  const f = data.formulation;
  return (
    <div className="m4-card">
      <div className="m4-row"><strong>Proposed formulation</strong><small>{f.problem_class} · {f.horizon}</small><DataBadge status={f.data_status} /></div>
      <strong className="m4-small-title">Strategies to compute</strong>
      <ul className="m4-list">{data.strategy_plan?.map((s) => <li key={s.key}><strong>{s.name}</strong> <code>{s.method}</code> — {s.objective}</li>)}</ul>
      <strong className="m4-small-title">Constraints</strong>
      <Table head={['Constraint', 'Expression', 'Values']} rows={f.constraints.map((c) => [c.name, <code key="e">{c.expression}</code>, c.values])} numericFrom={9} />
      <strong className="m4-small-title">Objective</strong><p className="m4-note">{f.objective}</p>
      {data.validation && (
        <>
          <strong className="m4-small-title">Formulation checks — {data.validation.status}</strong>
          <ul className="m4-list">{data.validation.checks.map((c) => <li key={c.check} className={`m4-check-${c.status}`}>{fmt.label(c.check)}: {c.detail}</li>)}</ul>
          {!data.validation.feasibility.feasible && <Notice tone="warn">The feasibility pre-check found no solution under these constraints{data.validation.feasibility.diagnostics?.summary ? ` — ${data.validation.feasibility.diagnostics.summary}` : ''}.</Notice>}
        </>
      )}
      <strong className="m4-small-title">Assumptions requiring your approval</strong>
      <ul className="m4-list">{data.assumptions.map((a, i) => <li key={i}>{a}</li>)}</ul>
      {data.notes?.length > 0 && <Notice tone="warn">{data.notes.join(' ')}</Notice>}
      {canApprove && (
        <div className="m4-approve">
          <textarea rows={2} placeholder="Optional comment" value={comment} onChange={(e) => setComment(e.target.value)} />
          <div className="m4-actions">
            <button className="m4-btn m4-btn-primary" disabled={busy} onClick={() => onApprove(true, comment)}><CheckCircle2 size={15} /> Approve & run optimization</button>
            <button className="m4-btn" disabled={busy} onClick={() => onApprove(false, comment)}>Reject formulation</button>
          </div>
          <small>To change a constraint instead, write the modification in the message box.</small>
        </div>
      )}
    </div>
  );
}

function Results({ rows, req, onOpenStrategies }: { rows: Record<string, unknown>[]; req: PlanningRequest; onOpenStrategies: (id: string) => void }) {
  const n = (v: unknown, d = 0) => fmt.num(v as number, d);
  const name = (r: Record<string, unknown>) => <span key="n"><strong>{String(r.name)}</strong>{r.duplicate_of ? <small> identical to {String(r.duplicate_of)}</small> : null}{r.status !== 'optimal' ? <> <StatusPill status={String(r.status)} /></> : null}</span>;
  return (
    <div className="m4-card">
      <strong className="m4-small-title">{req.problem_type === 'operational' ? 'Operating strategies (HiGHS MILP, validated)' : 'Trade-off analysis (HiGHS, validated)'}</strong>
      {req.problem_type === 'operational' ? (
        <Table head={['Strategy', 'Cost MUSD', 'Unserved GWh', 'Gas GWh', 'Imports GWh', 'Min reserve', 'Avg units']}
          rows={rows.map((r) => [name(r), n(r.operating_cost_musd, 1), n(r.unserved_gwh, 1), n(r.gas_gwh), n(r.imports_gwh), fmt.pct(r.min_reserve_margin as number), n(r.avg_units_in_service, 2)])} />
      ) : (
        <Table head={['Strategy', 'NPV MUSD', 'Invest. MUSD', 'CO₂ Mt', 'RE final', 'USD / t CO₂']}
          rows={rows.map((r) => [name(r), n(r.total_cost_npv_musd), n(r.total_investment_musd), n(r.total_emissions_mt, 1), fmt.pct(r.renewable_share_final_year as number), r.implied_abatement_cost_usd_per_t != null ? n(r.implied_abatement_cost_usd_per_t) : '—'])} />
      )}
      {req.strategy_ids.length > 0 && <button className="m4-btn" onClick={() => onOpenStrategies(req.id)}>View strategies & roadmaps</button>}
    </div>
  );
}

function Infeasible({ data }: { data: { diagnostics?: { summary: string; violations: { title: string; total_shortfall: number; unit: string; years: number[] }[] } } }) {
  const d = data?.diagnostics;
  if (!d) return null;
  return (
    <div className="m4-card m4-card-bad">
      <strong>Infeasibility diagnosis</strong><p className="m4-note">{d.summary}</p>
      <ul className="m4-list">{d.violations.map((v, k) => <li key={k}><strong>{v.title}</strong>{v.years.length ? ` (${v.years[0]}–${v.years[v.years.length - 1]})` : ''}: {fmt.num(v.total_shortfall, 1)} {v.unit}</li>)}</ul>
      <small>No strategy is reported. Relax a constraint in the message box (e.g. a later target year or a higher budget).</small>
    </div>
  );
}

export function DecisionReportView({ report, strategies, selection, canSelect, busy, onSelect }: {
  report: DecisionReport; strategies: StrategySummary[]; selection?: PlanningRequest['user_selection'] | null; canSelect: boolean; busy: boolean; onSelect: (id: string) => void;
}) {
  const rec = report.recommendation;
  const idOf = (key: string) => strategies.find((s) => s.key === key && !['superseded'].includes(s.status))?.id;
  return (
    <div className="m4-card">
      <strong>Decision report</strong>
      {rec ? (
        <Notice tone="ok"><strong>Recommended under your stated priorities: {rec.strategy_name}.</strong> {rec.statement} {rec.reason}
          <br /><small>The final decision belongs to you ({report.decision_owner}).</small></Notice>
      ) : <Notice tone="warn">No strategy can be recommended: no feasible strategy was found.</Notice>}
      {selection && <Notice tone="info">Your preferred option: <strong>{selection.strategy_name}</strong> {selection.follows_recommendation ? '(follows the recommendation)' : '(differs from the recommendation)'}.</Notice>}
      <div className="m4-options">
        {report.options.map((o) => (
          <div key={o.key} className={`m4-option ${rec?.strategy_key === o.key ? 'rec' : ''}`}>
            <strong>{o.name}</strong>{rec?.strategy_key === o.key && <span className="m4-tag">recommended</span>}
            <small>{o.objective}</small>
            <ul className="m4-list">{Object.entries(o.metrics).slice(0, 6).map(([k, v]) => <li key={k}>{fmt.label(k)}: {fmt.num(v, 2)}</li>)}</ul>
            {o.advantages.length > 0 && <small className="m4-ok-text">＋ {o.advantages.join('; ')}</small>}
            {o.disadvantages.length > 0 && <small className="m4-warn-text">－ {o.disadvantages.join('; ')}</small>}
            {o.risks.length > 0 && <small>Risks: {o.risks.join('; ')}</small>}
            {canSelect && idOf(o.key) && <button className="m4-btn m4-btn-small" disabled={busy} onClick={() => onSelect(idOf(o.key)!)}>{selection?.strategy_key === o.key ? 'Preferred ✓' : 'Mark as preferred'}</button>}
          </div>
        ))}
      </div>
      <strong className="m4-small-title">Explanation ({report.narrative.source})</strong>
      <AssistantMarkdown content={report.narrative.text} />
      <strong className="m4-small-title">Data used</strong>
      <ul className="m4-list">{report.data_used.map((d) => <li key={d.source}>{fmt.label(d.source)} <DataBadge status={d.data_status} /> — {d.used_for}</li>)}</ul>
      <strong className="m4-small-title">Limitations</strong>
      <ul className="m4-list">{report.limitations.map((l, i) => <li key={i}>{l}</li>)}</ul>
      <small>Computation: {report.computation.solver}, {report.computation.solves} solves in {report.computation.solver_seconds}s; {report.computation.n_feasible}/{report.computation.n_strategies} strategies feasible, validation {report.computation.all_validated ? 'passed' : 'incomplete'}.</small>
    </div>
  );
}
