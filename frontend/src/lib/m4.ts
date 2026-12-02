/** M4 API helper: same /api/v1 root as lib/api.ts, but readable error messages and DELETE support. */
const ROOT = '/api/v1/m4';

export class M4Error extends Error {
  constructor(message: string, public status: number) { super(message); }
}

async function request<T>(route: string, init?: RequestInit): Promise<T> {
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
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

export const m4Get = <T,>(route: string) => request<T>(route);
export const m4Post = <T,>(route: string, payload: unknown = {}) =>
  request<T>(route, { method: 'POST', body: JSON.stringify(payload) });
export const m4Delete = (route: string) => request<void>(route, { method: 'DELETE' });
export const m4Message = (error: unknown) => (error instanceof Error ? error.message : String(error));
