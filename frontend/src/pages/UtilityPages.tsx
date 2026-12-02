import { useState } from 'react';
import {
  CheckCircle2,
  Database,
  Download,
  FileText,
  Send,
  ShieldCheck,
  Sparkles,
  Zap,
} from 'lucide-react';
import { useQuery } from '@tanstack/react-query';

import { DemoNotice, ErrorState, Loading, PageHeading, Panel, Stat, Status } from '../components/UI';
import { useRuns } from '../hooks/useEnergyData';
import { api, post } from '../lib/api';
import type { Run } from '../types';

export function ReportsPage() {
  const runs = useRuns();
  const [title, setTitle] = useState('Tunisia Energy Intelligence — Demo Report');
  const [runId, setRunId] = useState('');
  const [error, setError] = useState('');
  const [result, setResult] = useState<{ download_url: string } | null>(null);
  const [sections, setSections] = useState(['Executive summary', 'Model results', 'Limitations']);

  async function generate() {
    setError('');
    setResult(null);
    try {
      const response = await post<{ download_url: string }>('/report', {
        title,
        run_id: runId,
        sections,
      });
      setResult(response);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : String(cause));
    }
  }

  return (
    <>
      <PageHeading title="Report Generation" description="Create traceable, source-aware PDF reports from published model runs." />
      <DemoNotice />
      <div className="report-types">
        {['Forecast report', 'Anomaly report', 'Country benchmark', 'Scenario report'].map((name, i) => (
          <div className={`report-type report-${i}`} key={name}>
            <FileText size={24} /><strong>{name}</strong><span>PDF template</span>
          </div>
        ))}
      </div>
      <div className="two-column reports-layout">
        <Panel title="Report builder">
          <label>Report title
            <input value={title} onChange={(e) => setTitle(e.target.value)} />
          </label>
          <label>Run ID
            <select value={runId} onChange={(e) => setRunId(e.target.value)}>
              <option value="">Select an existing run</option>
              {runs.data?.items.map((run) => <option value={run.run_id} key={run.run_id}>{run.model} · {run.run_id}</option>)}
            </select>
          </label>
          <div className="section-list">
            <strong>Included sections</strong>
            {['Executive summary', 'Model results', 'Methodology', 'Limitations'].map((name) => (
              <label className="checkbox-row" key={name}>
                <input type="checkbox" checked={sections.includes(name)} onChange={(e) => {
                  setSections((value) => e.target.checked ? [...value, name] : value.filter((item) => item !== name));
                }} />
                {name}
              </label>
            ))}
          </div>
          <button className="primary-button" disabled={!runId || !title.trim()} onClick={generate}>
            <FileText size={17} /> Generate PDF
          </button>
          {error && <p className="form-error">{error}</p>}
          {result && <a className="download-link" href={result.download_url} target="_blank" rel="noreferrer"><Download size={17} /> Open demo PDF</a>}
        </Panel>
        <Panel title="Report preview">
          <div className="paper-preview">
            <div className="paper-brand"><Zap size={21} /> TEIP</div>
            <span className="paper-tag">SYNTHETIC DEMONSTRATION</span>
            <h2>Energy Intelligence<br />Research Report</h2>
            <p>{title}</p>
            <div className="paper-line" />
            <strong>Executive summary</strong>
            <p>Illustrative report layout. Verified figures and source citations will appear after the real models and document index are connected.</p>
            <div className="paper-graph"><span /><span /><span /><span /><span /><span /><span /></div>
          </div>
        </Panel>
      </div>
    </>
  );
}

type ChatMessage = { role: 'user' | 'assistant'; text: string };

export function AssistantPage() {
  const [question, setQuestion] = useState('');
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [waiting, setWaiting] = useState(false);
  const prompts = [
    'Explain the latest energy anomaly',
    'Summarize the demand forecast',
    'Compare Tunisia and Morocco',
    'Recommend an energy scenario',
  ];

  async function send(text: string) {
    if (!text.trim() || waiting) return;
    setMessages((before) => [...before, { role: 'user', text }]);
    setQuestion('');
    setWaiting(true);
    try {
      const result = await post<{ answer: string }>('/assistant/chat', { question: text });
      setMessages((before) => [...before, { role: 'assistant', text: result.answer }]);
    } catch (cause) {
      setMessages((before) => [...before, { role: 'assistant', text: `Backend error: ${String(cause)}` }]);
    } finally {
      setWaiting(false);
    }
  }

  return (
    <>
      <PageHeading title="Energy Assistant" description="Ask questions across forecasts, anomalies, comparisons and scenarios." />
      <DemoNotice />
      <div className="assistant-context"><Sparkles size={17} /> Transversal RAG <span>·</span> Tunisia <span>·</span> Synthetic CSV v0.2 <Status tone="orange">SOURCES NOT INDEXED</Status></div>
      <div className="assistant-layout">
        <Panel title="TEIP Intelligence Assistant" className="chat-panel">
          <div className="chat-log">
            {messages.length === 0 ? (
              <div className="chat-welcome">
                <div className="chat-mark"><Zap size={33} /></div>
                <h2>Explore Tunisia’s energy system</h2>
                <p>Ask the assistant to explain a model result. Responses require verified source documents, which are not yet connected.</p>
              </div>
            ) : messages.map((item, index) => (
              <div className={`chat-message ${item.role}`} key={`${index}-${item.role}`}>{item.text}</div>
            ))}
          </div>
          <div className="prompt-chips">{prompts.map((prompt) => <button key={prompt} onClick={() => send(prompt)}>{prompt}</button>)}</div>
          <form className="chat-form" onSubmit={(event) => { event.preventDefault(); send(question); }}>
            <input placeholder="Ask about demand, anomalies, benchmarks or scenarios…" value={question} onChange={(event) => setQuestion(event.target.value)} />
            <button aria-label="Send question" className="primary-button" disabled={!question.trim() || waiting}><Send size={18} /></button>
          </form>
        </Panel>
        <Panel title="Sources & citations">
          <div className="source-empty">
            <div className="source-empty-icon"><FileText size={24} /></div>
            <strong>No indexed evidence yet</strong>
            <p>When the STEG PDFs and verified country references are indexed, cited passages, page numbers and model run IDs will appear here.</p>
          </div>
          <div className="source-metadata"><ShieldCheck size={17} /> No fabricated citations</div>
        </Panel>
      </div>
    </>
  );
}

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
