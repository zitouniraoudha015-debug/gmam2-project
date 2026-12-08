import { useEffect, useRef, useState } from 'react';
import { Activity, ChartNoAxesCombined, Globe2, Send, ShieldCheck, SlidersHorizontal, Zap } from 'lucide-react';

import { useLocation } from 'react-router-dom';

import { ChatLog, KnowledgeNotice, useAssistantChat } from '../components/assistant/chat';
import { PageHeading, Panel } from '../components/UI';
import { rowFields } from '../lib/assistantView';

const examples = [
  { label: 'M1 · Forecast', icon: ChartNoAxesCombined, question: 'Summarize the electricity demand forecast' },
  { label: 'M2 · Anomalies', icon: Activity, question: 'Which demand anomalies were detected, and why?' },
  { label: 'M3 · Benchmark', icon: Globe2, question: 'Compare Tunisia and Morocco' },
  { label: 'M4 · Scenarios', icon: SlidersHorizontal, question: 'Recommend an energy scenario' },
];

function Excerpt({ text }: { text: string }) {
  const fields = rowFields(text);
  return (
    <blockquote dir="auto" title={fields ? text : undefined}>
      {fields ? (
        <dl className="source-fields">
          {fields.map((field, index) => <div key={index}><dt>{field.label}</dt> <dd>{field.value}</dd></div>)}
        </dl>
      ) : text}
    </blockquote>
  );
}

export function AssistantPage() {
  const chat = useAssistantChat();
  const { messages, waiting, connected, send } = chat;
  const [question, setQuestion] = useState('');
  // A citation clicked here or in the floating widget; otherwise the latest reply is shown.
  const from = useLocation().state as { message: number; source: number } | null;
  const [picked, setPicked] = useState<{ message: number; source: number; at: number } | null>(() => (from ? { ...from, at: chat.messages.length } : null));

  const latest = messages.map((m) => m.role).lastIndexOf('assistant');
  const selected = picked && picked.at === messages.length ? picked : { message: latest, source: null };
  const shown = messages[selected.message];
  const view = shown?.role === 'assistant' && shown.view.kind !== 'not_connected' ? shown.view : null;

  const hasSources = view !== null && view.sources.length > 0;
  const input = useRef<HTMLInputElement>(null);
  function fill(example: string) {
    setQuestion(example);
    input.current?.focus();
  }

  useEffect(() => {
    if (picked) document.getElementById(`source-${picked.source}`)?.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  }, [picked]);

  return (
    <div className="assistant-page">
      <PageHeading title="Energy Assistant" description="Ask questions across forecasts, anomalies, comparisons and scenarios." />
      {!connected && <KnowledgeNotice />}
      <div className={`assistant-layout ${hasSources ? '' : 'solo'}`}>
        <Panel title="TEIP Intelligence Assistant" className="chat-panel">
          <ChatLog messages={messages} waiting={waiting} onCite={(message, source) => setPicked({ message, source, at: messages.length })}>
            <div className="chat-welcome">
              <div className="chat-mark"><Zap size={30} /></div>
              <h2>Ask about Tunisia’s energy system</h2>
              <p>Answers will cite the documents and model results they come from.</p>
              <div className="question-cards">
                {examples.map(({ label, icon: Icon, question: example }) => (
                  <button type="button" key={label} onClick={() => fill(example)}>
                    <span><Icon size={15} /> {label}</span>
                    {example}
                  </button>
                ))}
              </div>
            </div>
          </ChatLog>
          {messages.length > 0 && (
            <div className="prompt-chips">{examples.map(({ label, question: example }) => <button type="button" key={label} title={example} onClick={() => fill(example)}>{label}</button>)}</div>
          )}
          <form className="chat-form" onSubmit={(event) => { event.preventDefault(); if (!waiting) { send(question); setQuestion(''); } }}>
            <input ref={input} dir="auto" placeholder="Ask about demand, anomalies, benchmarks or scenarios…" value={question} onChange={(event) => setQuestion(event.target.value)} />
            <button aria-label="Send question" className="primary-button" disabled={!question.trim() || waiting}><Send size={18} /></button>
          </form>
          {!connected && <p className="chat-footnote">Sources appear beside each answer once the knowledge base is connected.</p>}
        </Panel>
        {view && hasSources && (
        <Panel title="Sources & citations" className="sources-panel">
          <ol className="source-list">
            {view.sources.map((s) => (
              <li id={`source-${s.number}`} key={s.number} className={selected.source === s.number ? 'active' : undefined}>
                <div className="source-head"><span className="source-number">{s.number}</span><strong title={s.path}>{s.document}</strong></div>
                <div className="source-where">
                  {s.location}
                  {s.years.length > 0 && ` · ${s.years.join(', ')}`}
                  {view.kind === 'answer' && !s.cited && ' · retrieved, not cited'}
                </div>
                <Excerpt text={s.excerpt} />
              </li>
            ))}
          </ol>
          <div className="source-metadata"><ShieldCheck size={17} /> Every answer is linked to its sources</div>
        </Panel>
        )}
      </div>
    </div>
  );
}
