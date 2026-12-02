const ROOT = '/api/v1';

/** Typed API wrapper with meaningful errors. Data processing stays on FastAPI. */
export async function api<T>(route: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${ROOT}${route}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });

  if (!response.ok) {
    const details = await response.text();
    throw new Error(`HTTP ${response.status}: ${details}`);
  }

  return response.json() as Promise<T>;
}

export function post<T>(route: string, payload: unknown): Promise<T> {
  return api<T>(route, {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}
