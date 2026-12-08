import { createContext, useContext, useEffect, useRef, useState, type ReactNode } from 'react';

import { streamAssistant, type AssistantHistoryTurn } from '../../lib/assistantStream';
import { toView, type AssistantView } from '../../lib/assistantView';
import AssistantIcon from './AssistantIcon';
import AssistantMarkdown from './AssistantMarkdown';

export type Message =
  | { role: 'user'; text: string }
  | { role: 'assistant'; view: AssistantView }
  | { role: 'error'; text: string; partial?: string };

type Chat = { messages: Message[]; waiting: boolean; draft: string; send: (text: string) => void };

const ChatContext = createContext<Chat | null>(null);

/** One conversation for the whole app, kept until the browser tab is reloaded. */
export function AssistantProvider({ children }: { children: ReactNode }) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [waiting, setWaiting] = useState(false);
  const [draft, setDraft] = useState('');
  const busy = useRef(false);

  async function send(text: string) {
    if (!text.trim() || busy.current) return;
    busy.current = true;
    const history = messages.flatMap((message): AssistantHistoryTurn[] => {
      if (message.role === 'user') return [{ role: 'user', text: message.text }];
      if (message.role === 'assistant' && message.view.kind === 'answer' && message.view.markdown.trim()) {
        return [{ role: 'assistant', text: message.view.markdown.slice(0, 4000) }];
      }
      return [];
    }).slice(-6);
    setMessages((before) => [...before, { role: 'user', text }]);
    setWaiting(true);
    let partial = '';
    try {
      const result = await streamAssistant(text, history, (delta) => {
        partial += delta;
        setDraft(partial);
      });
      setMessages((before) => [...before, { role: 'assistant', view: toView(result) }]);
    } catch (cause) {
      const message = cause instanceof Error ? cause.message : 'The assistant could not complete the response.';
      setMessages((before) => [...before, { role: 'error', text: message, partial }]);
    } finally {
      setDraft('');
      busy.current = false;
      setWaiting(false);
    }
  }

  return <ChatContext.Provider value={{ messages, waiting, draft, send }}>{children}</ChatContext.Provider>;
}

export function useAssistantChat(): Chat {
  const chat = useContext(ChatContext);
  if (!chat) throw new Error('AssistantProvider is missing');
  return chat;
}

function AssistantTurn({ children }: { children: ReactNode }) {
  return (
    <div className="chat-turn">
      <div className="chat-author"><AssistantIcon size={28} /> WATTan Assistant</div>
      {children}
    </div>
  );
}

function Reply({ view, onCite }: { view: AssistantView; onCite: (number: number) => void }) {
  if (view.kind === 'not_connected') {
    return <div className="chat-message assistant" role="alert">The assistant returned an unexpected response. Try again.</div>;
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
          {view.basis === 'general' && <p className="chat-basis">General knowledge, not taken from WATTan documents.</p>}
          {view.basis === 'documents' && view.sources.length === 0 && (
            <p className="chat-warning"><strong>No sources found.</strong> This answer is not backed by the knowledge base.</p>
          )}
          {view.sources.length > 0 && !cited && (
            <p className="chat-warning">This answer cites none of the retrieved passages.</p>
          )}
          <AssistantMarkdown content={view.markdown} sourceNumbers={view.sources.map((source) => source.number)} onCite={onCite} />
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
export function ChatLog({ messages, waiting, draft, onCite, children }: {
  messages: Message[];
  waiting: boolean;
  draft: string;
  onCite: (message: number, source: number) => void;
  children: ReactNode;
}) {
  const log = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (messages.length > 0) log.current?.scrollTo({ top: log.current.scrollHeight });
  }, [messages.length, waiting, draft]);

  return (
    <div className="chat-log" ref={log} aria-live="polite">
      {messages.length === 0 ? children : messages.map((item, index) => (item.role === 'assistant'
        ? <AssistantTurn key={index}><Reply view={item.view} onCite={(source) => onCite(index, source)} /></AssistantTurn>
        : item.role === 'user'
          ? <div className="chat-message user" dir="auto" key={index}>{item.text}</div>
          : <AssistantTurn key={index}>
            <div className="chat-message assistant">
              {item.partial && <AssistantMarkdown content={item.partial} />}
              <p className="chat-warning" role="alert">{item.text}</p>
            </div>
          </AssistantTurn>))}
      {waiting && <AssistantTurn>
        <div className="chat-message assistant" aria-live="off">
          {draft && <AssistantMarkdown content={draft} />}
          <span className="assistant-typing" role="status" aria-label={draft ? 'Streaming response' : 'Preparing response'}>
            <span aria-hidden="true" /><span aria-hidden="true" /><span aria-hidden="true" />
          </span>
        </div>
      </AssistantTurn>}
    </div>
  );
}
