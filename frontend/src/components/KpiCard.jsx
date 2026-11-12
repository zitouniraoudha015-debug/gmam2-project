import BarsChart from "../charts/BarsChart";
import StackAreaChart from "../charts/StackAreaChart";
import Heatmap from "../charts/Heatmap";
import ConnectedScatter from "../charts/ConnectedScatter";
import RankChart from "../charts/RankChart";
import StackColumns from "../charts/StackColumns";
import { fmt } from "../charts/shared";

const CHARTS = { bars: BarsChart, stackarea: StackAreaChart, heatmap: Heatmap, connected: ConnectedScatter, rank: RankChart, stackcols: StackColumns };
const TYPE = { bars: "Diverging bars", stackarea: "Stacked area", heatmap: "Heatmap", connected: "Connected scatter", rank: "Peer ranking", stackcols: "Stacked columns" };

function status(kpi, change) {
  if (change == null || Math.abs(change) < (kpi.unit === "%" ? 0.5 : 1)) return ["flat", "≈ unchanged"];
  const good = (kpi.better === "up") === change > 0;
  return [good ? "good" : "bad", good ? "improving" : "worsening"];
}

function Chip({ label, kpi, change }) {
  const [cls, word] = status(kpi, change);
  const arrow = change > 0 ? "▲" : change < 0 ? "▼" : "", sign = change > 0 ? "+" : change < 0 ? "−" : "";
  return (
    <span className={cls}>{label} <b>{arrow} {sign}{fmt(Math.abs(change), Math.abs(change) < 10 ? 1 : 0)} {kpi.change_unit}</b> · {word}</span>
  );
}

export default function KpiCard({ kpi, index, years, extras }) {
  const Chart = CHARTS[kpi.chart];
  return (
    <article className="card">
      <h2>{index + 1} · {kpi.name} <span className="type">{TYPE[kpi.chart]}</span></h2>
      <p className="q">{kpi.question}</p>
      <div className="top">
        <div className="val">{fmt(kpi.latest, kpi.decimals)}<small>{kpi.unit} · {kpi.last_year}</small></div>
        <div className="chips">
          <Chip label={`since ${kpi.first_year}`} kpi={kpi} change={kpi.change_total} />
          <Chip label="last 5 years" kpi={kpi} change={kpi.change_5y} />
        </div>
      </div>
      <div className="chart"><Chart kpi={kpi} years={years} extras={extras} /></div>
      <p className="read">{kpi.reading}</p>
      <div className="meta"><p><code>{kpi.formula}</code></p><p>Why it matters: {kpi.why}</p></div>
    </article>
  );
}
