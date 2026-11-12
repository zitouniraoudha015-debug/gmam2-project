import { useCallback, useEffect, useState } from "react";
import { fetchKpis, fetchExtras } from "./api";
import { TipContext } from "./hooks";
import KpiCard from "./components/KpiCard";
import Tooltip from "./components/Tooltip";
import { fmt } from "./charts/shared";

export default function App() {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [tip, setTip] = useState(null);
  const [theme, setTheme] = useState(null); // null = follow the system

  useEffect(() => {
    Promise.all([fetchKpis(), fetchExtras()]).then(([k, extras]) => setData({ ...k, extras })).catch((e) => setError(e.message));
  }, []);
  useEffect(() => {
    if (theme) document.documentElement.setAttribute("data-theme", theme);
  }, [theme]);

  const show = useCallback((e, title, lines) => setTip({ x: e.clientX, y: e.clientY, title, lines }), []);
  const hide = useCallback(() => setTip(null), []);
  const toggle = () => {
    const dark = theme ? theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
    setTheme(dark ? "light" : "dark");
  };

  return (
    <TipContext.Provider value={{ show, hide }}>
      <main className="wrap">
        <header>
          <p className="eyebrow">Tunisia · electricity · every year 2000–2025 · React + FastAPI</p>
          <h1>Tunisia Power System: 6 KPIs</h1>
          <p className="lede">Six indicators of supply security, asset productivity, grid efficiency and decarbonisation. Each card shows the latest value, the change since 2000 and over the last five years, and every year in between.</p>
          <button className="btn" type="button" onClick={toggle}>Switch light / dark</button>
        </header>
        {error && <p className="state err">Could not load data from the API: {error}. Is the backend running on port 8000?</p>}
        {!data && !error && <p className="state">Loading…</p>}
        {data && (
          <>
            <section className="grid" aria-label="Key performance indicators">
              {data.kpis.map((k, i) => <KpiCard key={k.id} kpi={k} index={i} years={data.years} extras={data.extras} />)}
            </section>
            <details className="all">
              <summary>All KPI values by year</summary>
              <div className="tbl">
                <table>
                  <thead><tr><th>Year</th>{data.kpis.map((k) => <th key={k.id}>{k.name}</th>)}</tr></thead>
                  <tbody>
                    {data.years.map((yr, i) => <tr key={yr}><td>{yr}</td>{data.kpis.map((k) => <td key={k.id}>{fmt(k.values[i], k.decimals)}</td>)}</tr>)}
                  </tbody>
                </table>
              </div>
            </details>
          </>
        )}
        <footer>Data served by the FastAPI backend (<code>/docs</code> lists the endpoints). Sources: Ember, World Bank, STEG annual reports. Definitions: <code>docs/kpi_definitions.md</code>.</footer>
      </main>
      <Tooltip tip={tip} />
    </TipContext.Provider>
  );
}
