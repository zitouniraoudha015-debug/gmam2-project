/** M4 API helper: same /api/v1 root as lib/api.ts, but readable error messages and DELETE support. */
import type { PlanningRequest } from '../types-m4';

const ROOT = '/api/v1/m4';

export class M4Error extends Error {
  constructor(message: string, public status: number) { super(message); }
}

async function fetchM4(route: string, init?: RequestInit): Promise<Response> {
  let response: Response;
  try {
    response = await fetch(`${ROOT}${route}`, {
      ...init,
      headers: { 'Content-Type': 'application/json', ...init?.headers },
    });
  } catch {
    throw new M4Error('The FastAPI backend is not reachable. Start it on port 8000 and retry.', 0);
  }
  if (!response.ok) {
    const text = await response.text();
    let detail = text;
    try {
      const parsed = JSON.parse(text);
      detail = typeof parsed.detail === 'string' ? parsed.detail
        : Array.isArray(parsed.detail) ? parsed.detail.map((d: { loc?: unknown[]; msg?: string }) => `${(d.loc ?? []).slice(1).join('.')}: ${d.msg}`).join('; ')
        : text;
    } catch { /* keep raw text */ }
    throw new M4Error(detail || `HTTP ${response.status}`, response.status);
  }
  return response;
}

async function request<T>(route: string, init?: RequestInit): Promise<T> {
  const response = await fetchM4(route, init);
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

export const m4Get = <T,>(route: string) => request<T>(route);
export const m4Post = <T,>(route: string, payload: unknown = {}) =>
  request<T>(route, { method: 'POST', body: JSON.stringify(payload) });
export const m4Delete = (route: string) => request<void>(route, { method: 'DELETE' });
export const m4Message = (error: unknown) => (error instanceof Error ? error.message : String(error));

export type PlanningProgress =
  | { type: 'progress'; node: string }
  | { type: 'message'; text: string };

type PlanningEvent = PlanningProgress
  | { type: 'done'; request: PlanningRequest }
  | { type: 'error'; message: string };

export async function m4Stream(
  route: string,
  payload: unknown,
  onProgress: (event: PlanningProgress) => void,
): Promise<PlanningRequest> {
  const response = await fetchM4(route, { method: 'POST', body: JSON.stringify(payload) });
  if (!response.body) throw new M4Error('The planning agent returned an empty stream.', response.status);

  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let pending = '';
  try {
    while (true) {
      const { value, done } = await reader.read();
      pending += value ?? '';
      const lines = pending.split('\n');
      pending = done ? '' : lines.pop() ?? '';
      for (const line of lines) {
        if (!line.trim()) continue;
        const event = JSON.parse(line) as PlanningEvent;
        if (event.type === 'error') throw new Error(event.message);
        if (event.type === 'done') return event.request;
        onProgress(event);
      }
      if (done) throw new Error('The planning agent connection closed before the reply was saved.');
    }
  } finally {
    await reader.cancel().catch(() => {});
    reader.releaseLock();
  }
}
