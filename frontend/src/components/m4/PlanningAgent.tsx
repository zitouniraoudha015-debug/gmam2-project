import { Bot, CheckCircle2, CircleDot, LoaderCircle, Plus, Send, ShieldCheck, User as UserIcon, XCircle } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { Panel } from '../UI';
import { m4Get, m4Post } from '../../lib/m4';
import type { ChatMessage, DecisionReport, Formulation, FormulationValidation, PlanningRequest, Question, StrategySummary, TraceStep } from '../../types-m4';
import { Busy, DataBadge, ErrorBox, Loader, Notice, StatusPill, Table, fmt, useM4, useM4Refresh } from './common';

const EXAMPLES = [
  'We expect electricity demand to increase next month. We have limited production capacity and want to minimize operational costs while satisfying demand.',
  'For the next 3 months, 500 MW of gas capacity is unavailable for maintenance. Minimize operating cost and gas consumption with a 10% reserve margin.',
  'Reduce CO2 emissions by 2035 with a limited investment budget while keeping electricity supply reliable.',
  'I want Tunisia to reduce gas dependence and increase renewable electricity by 2035, but I have a limited investment budget.',
  'Minimize cost while ensuring at least 40% renewable electricity by 2030 and reducing emissions by 25% by 2035.',
];
const WORKFLOW: [string, string][] = [
  ['understand_request', 'Request understanding'], ['check_completeness', 'Objective & constraint validation'],
  ['investigate_data', 'Data investigation (M1, M3, reference)'], ['ask_clarification', 'Clarification'],
  ['build_scenario', 'Scenario construction'], ['formulate_problem', 'Mathematical formulation'],
  ['validate_formulation', 'Formulation checks & feasibility'], ['human_approval', 'Human approval'],
  ['simulate_baseline', 'Energy simulation'], ['optimize_strategies', 'Optimization (Pyomo + HiGHS)'],
  ['validate_results', 'Result validation'], ['analyze_tradeoffs', 'Trade-off analysis'],
  ['explain_strategies', 'Strategy explanations'], ['build_decision_report', 'Recommendation & decision report'],
];
const OPTIMIZING_NODES = ['simulate_baseline', 'optimize_strategies', 'validate_results', 'analyze_tradeoffs', 'explain_strategies', 'build_decision_report'];

interface AgentInfo { llm_configured: boolean; llm_model: string | null; mode: string; llm_usage_today?: { calls: number; daily_call_limit: number | null } }

export function PlanningAgent({ onOpenStrategies }: { onOpenStrategies: (requestId: string) => void }) {
  const refresh = useM4Refresh();
  const list = useM4<PlanningRequest[]>('/agent/requests');
  const info = useM4<AgentInfo>('/agent/info');
  const [requestId, setRequestId] = useState<string | null>(null);
  const [req, setReq] = useState<PlanningRequest | null>(null);
  const [strategies, setStrategies] = useState<StrategySummary[]>([]);
  const [loadingReq, setLoadingReq] = useState(false);
  const [busy, setBusy] = useState<null | 'message' | 'optimize'>(null);
  const [error, setError] = useState<unknown>(null);
  const [text, setText] = useState('');
  const bottom = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setError(null);
    if (!requestId) { setReq(null); return; }
    setLoadingReq(true);
    m4Get<PlanningRequest>(`/agent/requests/${requestId}`).then(setReq).catch(setError).finally(() => setLoadingReq(false));
  }, [requestId]);
  useEffect(() => { bottom.current?.scrollIntoView({ behavior: 'smooth', block: 'nearest' }); }, [req?.messages?.length, busy]);

  const nStrategies = req?.strategy_ids?.length ?? 0;
  useEffect(() => {
    if (!req?.id || nStrategies === 0) { setStrategies([]); return; }
    m4Get<StrategySummary[]>(`/strategies?request_id=${req.id}`).then(setStrategies).catch(() => setStrategies([]));
  }, [req?.id, nStrategies, req?.user_selection?.strategy_id]);

  const run = async (kind: 'message' | 'optimize', job: () => Promise<PlanningRequest>) => {
    setBusy(kind); setError(null);
    try { const r = await job(); setReq(r); setRequestId(r.id); setText(''); refresh('/agent'); refresh('/strategies'); }
    catch (e) { setError(e); } finally { setBusy(null); }
  };
  const send = (message: string | null, answers?: Record<string, unknown>) =>
    run('message', () => req ? m4Post<PlanningRequest>(`/agent/requests/${req.id}/message`, { message, answers }) : m4Post<PlanningRequest>('/agent/requests', { message }));
  const approve = (ok: boolean, comment: string) => req && run(ok ? 'optimize' : 'message', () => m4Post<PlanningRequest>(`/agent/requests/${req.id}/approve`, { approve: ok, comment }));
  const select = (strategyId: string) => req && run('message', () => m4Post<PlanningRequest>(`/agent/requests/${req.id}/select`, { strategy_id: strategyId }));

  const canWrite = !req || !['optimizing', 'approved'].includes(req.status);
  const i = info.data;

  return (
    <div className="m4-agent">
      <aside className="m4-side">
        <div className="m4-row-between"><h4>Planning requests</h4>
          <button className="m4-btn m4-btn-small" onClick={() => setRequestId(null)}><Plus size={13} /> New</button></div>
        {list.isLoading && <small>Loading…</small>}
        {list.data?.length === 0 && <small>No requests yet.</small>}
        {list.data?.map((r) => (
          <button key={r.id} className={`m4-list-btn ${r.id === requestId ? 'on' : ''}`} onClick={() => setRequestId(r.id)}>
            <strong>{r.title}</strong><span className="m4-row-between"><StatusPill status={r.status} /><small>{fmt.date(r.updated_at).split(',')[0]}</small></span></button>
        ))}
      </aside>

      <div className="m4-stack m4-conversation">
        <Notice tone="info">
          Describe a long-term planning goal or a short-term operating problem. The agent investigates the data, asks for missing values, proposes a formulation for your approval, then runs the optimizer and recommends an option — you decide.
          {' '}{i && (i.llm_configured ? `LLM: ${i.llm_model}${i.llm_usage_today?.daily_call_limit ? ` · ${i.llm_usage_today.calls}/${i.llm_usage_today.daily_call_limit} calls today` : ''}.` : 'Running in deterministic mode (no LLM key configured): numbers always come from the optimizer.')}
        </Notice>
        {error !== null && <ErrorBox error={error} />}
        {loadingReq ? <Loader /> : !req ? (
          <Panel title="New planning request">
            <p className="m4-note">State objectives (what to optimize) and constraints (limits that must hold). Examples:</p>
            <div className="m4-examples">{EXAMPLES.map((e) => <button key={e} className="m4-example" onClick={() => setText(e)}>{e}</button>)}</div>
          </Panel>
        ) : (
          <div className="m4-stack">
            <div className="m4-row">
              <StatusPill status={req.status} />
              {req.problem_type && <span className="m4-tag">{req.problem_type === 'operational' ? 'Operational (MILP)' : 'Long-term planning (LP)'}</span>}
              {req.investigation && <DataBadge status={req.investigation.data_status} />}
            </div>
            {req.messages?.map((m, k) => (
              <Message key={k} m={m} req={req} last={k === (req.messages?.length ?? 0) - 1} busy={!!busy} onAnswer={(a) => send(null, a)} onApprove={approve}
                strategies={strategies} onSelect={select} onOpenStrategies={onOpenStrategies} />
            ))}
            {busy === 'optimize' && <Busy>Simulating the system and solving several optimization problems with HiGHS… this takes a few seconds.</Busy>}
            {req.status === 'pending_review' && <Notice tone="ok">Strategies are ready for review{req.user_selection ? ` — your preferred option is “${req.user_selection.strategy_name}”` : ' — mark your preferred option in the report above'}. Approve or reject them in the Strategies tab.</Notice>}
            {req.status === 'revision_requested' && req.admin_feedback && <Notice tone="warn">A revision was requested: “{req.admin_feedback.comment}”. Describe the modification below; a new formulation will be proposed for approval.</Notice>}
            <div ref={bottom} />
          </div>
        )}
        {canWrite && (
          <form className="m4-compose" onSubmit={(e) => { e.preventDefault(); if (text.trim()) send(text.trim()); }}>
            <textarea aria-label="Message to the planning agent" rows={3} value={text} onChange={(e) => setText(e.target.value)}
              placeholder={req ? "Answer, modify a constraint (e.g. 'set the budget to 8000 MUSD'), or add a target…" : 'Describe your planning objectives and constraints…'}
              onKeyDown={(e) => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey) && text.trim()) send(text.trim()); }} />
            <button className="m4-btn m4-btn-primary" disabled={!!busy || !text.trim()} aria-label="Send">{busy === 'message' ? <LoaderCircle size={16} className="m4-spin" /> : <Send size={16} />}</button>
          </form>
        )}
      </div>

      <aside className="m4-stack">
        <Workflow trace={req?.trace ?? []} status={req?.status} busy={busy} />
        {req?.understanding && (
          <Panel title="Understanding">
            <p className="m4-note"><strong>{req.understanding.problem_type_label}</strong> — {req.understanding.time_horizon}</p>
            {([['Objectives', req.understanding.objectives], ['Constraints', req.understanding.constraints], ['Resources', req.understanding.resources], ['Missing', req.understanding.missing_information]] as [string, string[]][])
              .filter(([, v]) => v?.length).map(([k, v]) => <div key={k}><strong className="m4-small-title">{k}</strong><ul className="m4-list">{v.map((x, i) => <li key={i}>{x}</li>)}</ul></div>)}
          </Panel>
        )}
        {req?.investigation && (
          <Panel title="Investigation" action={<small>{req.investigation.planner}</small>}>
            <ul className="m4-list">{req.investigation.findings.map((f, i) => <li key={i}>{f}</li>)}</ul>
            {req.investigation.missing_information.length > 0 && <Notice tone="warn">{req.investigation.missing_information.join(' ')}</Notice>}
            <div className="m4-chips">{req.investigation.tool_calls.map((c, k) => <span key={k} className={`m4-chip ${c.status === 'ok' ? '' : 'bad'}`}>{c.tool}</span>)}</div>
          </Panel>
        )}
        {req?.llm_usage && req.llm_usage.calls > 0 && <Panel title="LLM usage"><p className="m4-note">{req.llm_usage.successful}/{req.llm_usage.calls} calls · {fmt.num(req.llm_usage.total_tokens)} tokens · {req.llm_usage.models.join(', ') || '—'}</p></Panel>}
        {req?.warnings && req.warnings.length > 0 && <Notice tone="warn">{req.warnings.join(' ')}</Notice>}
      </aside>
    </div>
  );
}

function Workflow({ trace, status, busy }: { trace: TraceStep[]; status?: string; busy: string | null }) {
  const done = new Map<string, TraceStep>(); trace.forEach((t) => done.set(t.node, t));
  const approved = trace.some((t) => t.node === 'simulate_baseline');
  return (
    <Panel title="Workflow status">
      <ol className="m4-flow">
        {WORKFLOW.map(([id, label]) => {
          const step = done.get(id); const gate = id === 'human_approval'; const gateDone = gate && approved;
          const waiting = (gate && status === 'awaiting_approval') || (id === 'ask_clarification' && status === 'needs_clarification');
          const running = busy === 'optimize' && !step && OPTIMIZING_NODES.includes(id);
          return (
            <li key={id} className={step || gateDone || waiting ? 'on' : ''}>
              {step?.status === 'error' ? <XCircle size={14} className="m4-bad" /> : step || gateDone ? <CheckCircle2 size={14} className="m4-ok" />
                : running ? <LoaderCircle size={14} className="m4-spin" /> : <CircleDot size={14} className={waiting ? 'm4-warn' : 'm4-dim'} />}
              <div><strong>{label}{gate && <ShieldCheck size={11} />}</strong>
                {step && <small>{step.summary} · {step.seconds}s</small>}
                {waiting && <small className="m4-warn-text">Waiting for you</small>}</div>
            </li>
          );
        })}
      </ol>
    </Panel>
  );
}

function Message({ m, req, last, busy, onAnswer, onApprove, strategies, onSelect, onOpenStrategies }: {
  m: ChatMessage; req: PlanningRequest; last: boolean; busy: boolean; onAnswer: (a: Record<string, unknown>) => void;
  onApprove: (ok: boolean, c: string) => void; strategies: StrategySummary[]; onSelect: (id: string) => void; onOpenStrategies: (id: string) => void;
}) {
  const mine = m.role === 'user';
  const Icon = m.role === 'assistant' ? Bot : m.role === 'admin' ? ShieldCheck : UserIcon;
  return (
    <div className={`m4-msg ${mine ? 'mine' : ''}`}>
      <div className={`m4-avatar ${m.role}`}><Icon size={15} /></div>
      <div className="m4-msg-body">
        <div className="m4-bubble">{m.content}</div>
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
      <p className="m4-note m4-pre">{report.narrative.text}</p>
      <strong className="m4-small-title">Data used</strong>
      <ul className="m4-list">{report.data_used.map((d) => <li key={d.source}>{fmt.label(d.source)} <DataBadge status={d.data_status} /> — {d.used_for}</li>)}</ul>
      <strong className="m4-small-title">Limitations</strong>
      <ul className="m4-list">{report.limitations.map((l, i) => <li key={i}>{l}</li>)}</ul>
      <small>Computation: {report.computation.solver}, {report.computation.solves} solves in {report.computation.solver_seconds}s; {report.computation.n_feasible}/{report.computation.n_strategies} strategies feasible, validation {report.computation.all_validated ? 'passed' : 'incomplete'}.</small>
    </div>
  );
}
