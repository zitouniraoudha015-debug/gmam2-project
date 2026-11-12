import { useState } from "react";
import { useWidth, useTip } from "../hooks";
import { Legend, YAxis, XYears, Txt, fmt, yearAt } from "./shared";

/** Stacked area: share of maximum output produced vs idle. */
export default function StackAreaChart({ kpi, years }) {
  const [ref, W] = useWidth();
  const tip = useTip();
  const [cur, setCur] = useState(null);
  const H = 220, m = { l: 46, r: 12, t: 12, b: 24 }, iw = W - m.l - m.r, ih = H - m.t - m.b, n = years.length;
  const x = (i) => m.l + (i * iw) / (n - 1), y = (v) => m.t + ih - (v / 100) * ih;
  const top = kpi.values.map((v, i) => `${x(i)},${y(v)}`);
  const last = kpi.values.at(-1);
  return (
    <>
      <div ref={ref}>
        <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`${kpi.name} by year`}>
          <YAxis m={m} W={W} ih={ih} ticks={[0, 25, 50, 75, 100]} lo={0} hi={100} suffix="%" />
          <XYears years={years} x={x} H={H} />
          <path d={`M${x(0)},${y(0)}L${top.join("L")}L${x(n - 1)},${y(0)}Z`} fill="var(--c1)" opacity=".85" />
          <path d={`M${x(0)},${y(100)}L${x(n - 1)},${y(100)}L${[...top].reverse().join("L")}Z`} fill="var(--idle)" />
          <path d={`M${top.join("L")}`} fill="none" stroke="var(--surface)" strokeWidth="1.5" />
          <Txt x={x(n - 1) - 6} y={y(last / 2) + 4} anchor="end" fill="#fff" mono={false} weight={600}>{fmt(last, 0)}% used</Txt>
          {cur != null && <line x1={x(cur)} x2={x(cur)} y1={m.t} y2={m.t + ih} stroke="var(--ink)" opacity=".5" />}
          <rect x={m.l} y={m.t} width={iw} height={ih} fill="transparent"
            onPointerMove={(e) => { const i = yearAt(e, e.currentTarget.getBoundingClientRect(), n, true); setCur(i);
              tip.show(e, String(years[i]), [`Produced ${fmt(kpi.values[i], 1)}%`, `Idle ${fmt(100 - kpi.values[i], 1)}%`]); }}
            onPointerLeave={() => { setCur(null); tip.hide(); }} />
        </svg>
      </div>
      <Legend items={[{ c: "var(--c1)", l: "Output produced" }, { c: "var(--idle)", l: "Idle capacity" }]} />
    </>
  );
}
