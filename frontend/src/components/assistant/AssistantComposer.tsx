import { ArrowUp } from 'lucide-react';
import type { FormEvent, RefObject } from 'react';

export default function AssistantComposer({ question, setQuestion, waiting, send, inputRef, placeholder }: {
  question: string;
  setQuestion: (value: string) => void;
  waiting: boolean;
  send: (text: string) => void;
  inputRef: RefObject<HTMLInputElement | null>;
  placeholder: string;
}) {
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const text = question.trim();
    if (!text || waiting) return;
    send(text);
    setQuestion('');
    inputRef.current?.focus();
  }

  return (
    <form className="chat-form" onSubmit={submit}>
      <input
        ref={inputRef}
        type="text"
        dir="auto"
        aria-label="Your question"
        enterKeyHint="send"
        maxLength={2000}
        placeholder={placeholder}
        value={question}
        onChange={(event) => setQuestion(event.target.value)}
      />
      <button type="submit" className="chat-send" aria-label="Send question" disabled={!question.trim() || waiting}>
        <ArrowUp size={20} strokeWidth={2.5} aria-hidden="true" />
      </button>
    </form>
  );
}
