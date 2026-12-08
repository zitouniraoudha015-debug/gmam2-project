import { useEffect, useRef, useState } from 'react';
import { Maximize2, X } from 'lucide-react';
import { Link, useLocation, useNavigate } from 'react-router-dom';

import { promptsFor } from '../../lib/assistantPrompts';
import AssistantComposer from './AssistantComposer';
import AssistantIcon from './AssistantIcon';
import { ChatLog, useAssistantChat } from './chat';

export default function AssistantWidget() {
  const { pathname } = useLocation();
  const navigate = useNavigate();
  const { messages, waiting, draft, send } = useAssistantChat();
  const [open, setOpen] = useState(false);
  const [question, setQuestion] = useState('');
  const input = useRef<HTMLInputElement>(null);
  const button = useRef<HTMLButtonElement>(null);
  const hidden = pathname.startsWith('/assistant');

  // In memory only: stays off across in-app navigation, comes back after a browser refresh.
  const [opened, setOpened] = useState(false);
  const [hint, setHint] = useState(false);

  useEffect(() => {
    if (!open && !hidden) return;
    setOpened(true);
    setHint(false);
  }, [open, hidden]);

  // The tooltip: once, 4s after loading, for 5s.
  useEffect(() => {
    if (opened || hidden) return;
    const show = setTimeout(() => setHint(true), 4000);
    return () => clearTimeout(show);
  }, [opened, hidden]);

  useEffect(() => {
    if (!hint) return;
    const hide = setTimeout(() => setHint(false), 5000);
    return () => clearTimeout(hide);
  }, [hint]);

  function close() {
    setOpen(false);
    button.current?.focus();
  }

  useEffect(() => {
    if (hidden) setOpen(false);
  }, [hidden]);

  useEffect(() => {
    if (!open) return;
    input.current?.focus({ preventScroll: true });
    const onKey = (event: KeyboardEvent) => { if (event.key === 'Escape') close(); };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [open]);

  if (hidden) return null;

  return (
    <div className="assistant-widget">
      <section className={`widget-panel ${open ? 'open' : ''}`} role="dialog" aria-label="WATTan Assistant">
        <header>
          <strong><AssistantIcon /> WATTan Assistant</strong>
          <Link to="/assistant" aria-label="Open full page" title="Open full page"><Maximize2 size={15} /></Link>
          <button type="button" onClick={close} aria-label="Close assistant" title="Close"><X size={16} /></button>
        </header>
        <ChatLog
          messages={messages}
          waiting={waiting}
          draft={draft}
          onCite={(message, source) => navigate('/assistant', { state: { message, source } })}
        >
          <p className="widget-intro">Ask a question about energy.</p>
        </ChatLog>
        <div className="prompt-chips">{promptsFor(pathname).map((prompt) => <button type="button" key={prompt} disabled={waiting} onClick={() => send(prompt)}>{prompt}</button>)}</div>
        <AssistantComposer
          inputRef={input} question={question} setQuestion={setQuestion} waiting={waiting} send={send}
          placeholder="Ask a question…"
        />
        <Link className="widget-full-link" to="/assistant">Open full assistant</Link>
      </section>
      {hint && !open && (
        <button type="button" className="widget-hint" onClick={() => setOpen(true)}>Need help? Ask WATTan</button>
      )}
      <button
        ref={button}
        type="button"
        className={`widget-button ${opened || open ? '' : 'attention'}`}
        onClick={() => (open ? close() : setOpen(true))}
        aria-label={open ? 'Close assistant' : 'Open assistant'}
        aria-expanded={open}
      >
        <AssistantIcon size={52} />
      </button>
    </div>
  );
}
