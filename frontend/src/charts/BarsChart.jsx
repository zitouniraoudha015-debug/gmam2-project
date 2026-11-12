import { useWidth, useTip } from "../hooks";
import { Legend, YAxis, XYears, niceTicks, fmt } from "./shared";

/** Diverging bars: positive = net importer, negative = net exporter. */
export default function BarsChart({ kpi, years }) {
  const [ref, W] = useWidth();
  const tip = useTip();
  const H = 220, m = { l: 46, r: 12, t: 12, b: 24 }, iw = W - m.l - m.r, ih = H - m.t - m.b;
  const tk = niceTicks(Math.min(0, ...kpi.values), Math.max(...kpi.values), 4), lo = tk[0], hi = tk.at(-1);
  const gw = iw / years.length, y = (v) => m.t + ih - ((v - lo) / (hi - lo)) * ih, x = (i) => m.l + gw * i + gw / 2;
  return (
    <>
      <div ref={ref}>
        <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`${kpi.name} by year`}>
          <YAxis m={m} W={W} ih={ih} ticks={tk} lo={lo} hi={hi} suffix="%" />
          <XYears years={years} x={x} H={H} />
          {kpi.values.map((v, i) => (
            <rect key={i} x={m.l + gw * i + 1.5} y={Math.min(y(0), y(v))} width={Math.max(2, gw - 3)} height={Math.max(1, Math.abs(y(v) - y(0)))} rx="1.5"
              fill={v >= 0 ? "var(--c2)" : "var(--c3)"}
              onPointerMove={(e) => tip.show(e, String(years[i]), [`${fmt(v, 1)}% ${v >= 0 ? "net imports" : "net exports"}`])} onPointerLeave={tip.hide} />
          ))}
        </svg>
      </div>
      <Legend items={[{ c: "var(--c2)", l: "Net importer" }, { c: "var(--c3)", l: "Net exporter" }]} />
    </>
  );
}
