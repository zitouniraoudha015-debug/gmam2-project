import { useEffect, useRef, useState } from 'react';
import { Activity, ChartNoAxesCombined, Globe2, ShieldCheck, Sun, X } from 'lucide-react';

import { useLocation } from 'react-router-dom';

import AssistantComposer from '../components/assistant/AssistantComposer';
import AssistantIcon from '../components/assistant/AssistantIcon';
import { ChatLog, useAssistantChat } from '../components/assistant/chat';
import { PageHeading, Panel } from '../components/UI';
import { assistantQuestions } from '../lib/assistantPrompts';
import { rowFields } from '../lib/assistantView';

const examples = [
  { label: 'Electricity statistics', icon: ChartNoAxesCombined, question: assistantQuestions.production },
  { label: 'M2 anomaly report', icon: Activity, question: assistantQuestions.anomaly },
  { label: 'Country comparison', icon: Globe2, question: assistantQuestions.comparison },
  { label: 'Energy basics', icon: Sun, question: assistantQuestions.solar },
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
  const { messages, waiting, draft, send } = chat;
  const [question, setQuestion] = useState('');
  const [dismissedFor, setDismissedFor] = useState<number | null>(null);
  // A citation clicked here or in the floating widget; otherwise the latest reply is shown.
  const from = useLocation().state as { message: number; source: number } | null;
  const [picked, setPicked] = useState<{ message: number; source: number; at: number } | null>(() => (from ? { ...from, at: chat.messages.length } : null));

  const latest = messages.map((m) => m.role).lastIndexOf('assistant');
  const selected = picked && picked.at === messages.length ? picked : { message: latest, source: null };
  const shown = messages[selected.message];
  const view = shown?.role === 'assistant' && shown.view.kind !== 'not_connected' ? shown.view : null;

  const hasSources = view !== null && view.sources.length > 0 && dismissedFor !== latest;
  const input = useRef<HTMLInputElement>(null);
  function fill(example: string) {
    setQuestion(example);
    input.current?.focus();
  }

  function showCitation(message: number, source: number) {
    setDismissedFor(null);
    setPicked({ message, source, at: messages.length });
  }

  function closeSources() {
    setDismissedFor(latest);
    input.current?.focus();
  }

  useEffect(() => {
    if (hasSources && selected.source !== null) {
      document.getElementById(`source-${selected.source}`)?.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    }
  }, [hasSources, selected.message, selected.source]);

  return (
    <div className="assistant-page">
      <PageHeading title="Energy Assistant" description="Explore Tunisia’s electricity data, country comparisons, and M2 diagnostic reports." />
      <div className={`assistant-layout ${hasSources ? '' : 'solo'}`}>
        <Panel title="WATTan Intelligence Assistant" className="chat-panel">
          <ChatLog messages={messages} waiting={waiting} draft={draft} onCite={showCitation}>
            <div className="chat-welcome">
              <div className="chat-mark"><AssistantIcon size={64} /></div>
              <h2>Ask about Tunisia’s energy system</h2>
              <p>Data answers include citations to the indexed datasets and reports.</p>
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
          <AssistantComposer
            inputRef={input} question={question} setQuestion={setQuestion} waiting={waiting} send={send}
            placeholder="Ask about electricity, comparisons, or anomalies…"
          />
        </Panel>
        {view && hasSources && (
        <Panel title="Sources & citations" className="sources-panel" action={
          <button type="button" className="sources-close" onClick={closeSources}
            aria-label="Close sources and citations" title="Close sources and citations">
            <X size={17} aria-hidden="true" />
          </button>
        }>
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
