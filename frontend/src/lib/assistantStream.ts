import type { RagResponse } from './assistantTypes';
import { isRagResponse } from './assistantView';

export type AssistantHistoryTurn = { role: 'user' | 'assistant'; text: string };

export async function streamAssistant(
  question: string,
  history: AssistantHistoryTurn[],
  onDelta: (text: string) => void,
): Promise<RagResponse> {
  const response = await fetch('/api/v1/assistant/chat/stream', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Accept: 'application/x-ndjson' },
    body: JSON.stringify({ question, history }),
  });
  if (!response.ok) {
    const details = await response.json().catch(() => null);
    throw new Error(typeof details?.detail === 'string' ? details.detail : `Assistant request failed (HTTP ${response.status}).`);
  }
  const reader = response.body?.getReader();
  if (!reader) throw new Error('The assistant response stream is unavailable.');

  const decoder = new TextDecoder();
  let pending = '';
  function consume(line: string): RagResponse | undefined {
    if (!line.trim()) return;
    const event = JSON.parse(line);
    if (event.type === 'delta' && typeof event.text === 'string') {
      onDelta(event.text);
    } else if (event.type === 'done' && isRagResponse(event.response)) {
      return event.response;
    } else if (event.type === 'error' && typeof event.message === 'string') {
      throw new Error(event.message);
    } else {
      throw new Error('The assistant sent an invalid response event.');
    }
  }

  try {
    while (true) {
      const { value, done } = await reader.read();
      if (done) {
        const final = consume(pending + decoder.decode());
        if (final) return final;
        throw new Error('The assistant connection ended before the response was complete.');
      }
      pending += decoder.decode(value, { stream: true });
      const parts = pending.split('\n');
      pending = parts.pop() ?? '';
      for (const line of parts) {
        const final = consume(line);
        if (final) return final;
      }
    }
  } finally {
    await reader.cancel().catch(() => undefined);
    reader.releaseLock();
  }
}
