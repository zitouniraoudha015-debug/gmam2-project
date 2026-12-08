import { createContext, useContext, useEffect, useRef, useState, type ReactNode } from 'react';
import { Zap } from 'lucide-react';

import { post } from '../../lib/api';
import { toView, type AssistantView } from '../../lib/assistantView';

export type Message =
  | { role: 'user'; text: string }
  | { role: 'assistant'; view: AssistantView }
  | { role: 'error'; text: string };

type Chat = { messages: Message[]; waiting: boolean; connected: boolean; send: (text: string) => void };

const ChatContext = createContext<Chat | null>(null);

/** One conversation for the whole app, kept until the browser tab is reloaded. */
export function AssistantProvider({ children }: { children: ReactNode }) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [waiting, setWaiting] = useState(false);
  const busy = useRef(false);

  async function send(text: string) {
    if (!text.trim() || busy.current) return;
    busy.current = true;
    setMessages((before) => [...before, { role: 'user', text }]);
    setWaiting(true);
    try {
      const result = await post<unknown>('/assistant/chat', { question: text });
      setMessages((before) => [...before, { role: 'assistant', view: toView(result) }]);
    } catch (cause) {
      setMessages((before) => [...before, { role: 'error', text: `Backend error: ${String(cause)}` }]);
    } finally {
      busy.current = false;
      setWaiting(false);
    }
  }

  const replies = messages.flatMap((m) => (m.role === 'assistant' ? [m.view] : []));
  const connected = replies.length > 0 && replies[replies.length - 1].kind !== 'not_connected';

  return <ChatContext.Provider value={{ messages, waiting, connected, send }}>{children}</ChatContext.Provider>;
}

export function useAssistantChat(): Chat {
  const chat = useContext(ChatContext);
  if (!chat) throw new Error('AssistantProvider is missing');
  return chat;
}

export function KnowledgeNotice() {
  return <p className="chat-warning knowledge-notice" role="note">The knowledge base isn’t connected yet. You can browse example questions now.</p>;
}

function AssistantTurn({ children }: { children: ReactNode }) {
  return (
    <div className="chat-turn">
      <div className="chat-author"><span><Zap size={11} /></span> TEIP Assistant</div>
      {children}
    </div>
  );
}

function Reply({ view, onCite }: { view: AssistantView; onCite: (number: number) => void }) {
  if (view.kind === 'not_connected') {
    return <div className="chat-message assistant">Not available until the knowledge base is connected.</div>;
  }
  const cited = view.sources.some((s) => s.cited);
  return (
    <div className="chat-message assistant">
      {view.missingYears.map(({ year, closest }) => (
        <p className="chat-warning" key={year}>
          No data for {year}.{closest != null && ` Closest available year: ${closest}.`}
        </p>
      ))}
      {view.keywordOnly && <p className="chat-warning">Semantic search was unavailable, so only keyword search was used.</p>}
      {view.kind === 'model_unavailable' ? (
        <div className="chat-state">
          <strong>Language model unavailable</strong>
          <p>No answer was generated. {view.sources.length > 0 ? 'The retrieved passages are listed in the sources panel.' : 'No passages were retrieved either.'}</p>
        </div>
      ) : (
        <>
          {view.basis === 'general' && <p className="chat-basis">General knowledge, not taken from TEIP documents.</p>}
          {view.basis === 'documents' && view.sources.length === 0 && (
            <p className="chat-warning"><strong>No sources found.</strong> This answer is not backed by the knowledge base.</p>
          )}
          {view.sources.length > 0 && !cited && (
            <p className="chat-warning">This answer cites none of the retrieved passages.</p>
          )}
          <div className="chat-answer" dir="auto">
            {view.parts.map((part, index) => ('cite' in part
              ? <button type="button" className="chat-cite" key={index} onClick={() => onCite(part.cite)} aria-label={`Show source ${part.cite}`}>{part.cite}</button>
              : part.bold ? <strong key={index}>{part.text}</strong> : <span key={index}>{part.text}</span>))}
          </div>
        </>
      )}
      {view.sources.length > 0 && (
        <button type="button" className="chat-sources-link" onClick={() => onCite(view.sources[0].number)}>
          {view.sources.length} retrieved passage{view.sources.length > 1 ? 's' : ''}
        </button>
      )}
    </div>
  );
}

/** Scrolling message list; `children` is shown while the conversation is empty. */
export function ChatLog({ messages, waiting, onCite, children }: {
  messages: Message[];
  waiting: boolean;
  onCite: (message: number, source: number) => void;
  children: ReactNode;
}) {
  const log = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (messages.length > 0) log.current?.scrollTo({ top: log.current.scrollHeight });
  }, [messages.length, waiting]);

  return (
    <div className="chat-log" ref={log} aria-live="polite">
      {messages.length === 0 ? children : messages.map((item, index) => (item.role === 'assistant'
        ? <AssistantTurn key={index}><Reply view={item.view} onCite={(source) => onCite(index, source)} /></AssistantTurn>
        : item.role === 'user'
          ? <div className="chat-message user" dir="auto" key={index}>{item.text}</div>
          : <AssistantTurn key={index}><div className="chat-message assistant">{item.text}</div></AssistantTurn>))}
      {waiting && <AssistantTurn><div className="chat-message assistant">Searching…</div></AssistantTurn>}
    </div>
  );
}
