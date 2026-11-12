// All data comes from the FastAPI backend (proxied to /api in development).
async function get(path) {
  const r = await fetch(`/api${path}`);
  if (!r.ok) throw new Error(`${path}: ${r.status} ${r.statusText}`);
  return r.json();
}

export const fetchKpis = () => get("/kpis");
export const fetchExtras = () => get("/extras");
