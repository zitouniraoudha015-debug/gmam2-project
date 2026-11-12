import { useWidth, useTip } from "../hooks";
import { Legend, Txt, fmt } from "./shared";

/** Decade grid: one cell per year, shaded by value. */
export default function Heatmap({ kpi, years }) {
  const [ref, W] = useWidth();
  const tip = useTip();
  const lo = Math.min(...kpi.values), hi = Math.max(...kpi.values);
  const ml = 58, gap = 3, cw = (W - ml) / 10, ch = 40, top = 18, decades = [2000, 2010, 2020];
  const H = top + decades.length * (ch + gap);
  return (
    <>
      <div ref={ref}>
        <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`${kpi.name} by year, decade grid`}>
          {Array.from({ length: 10 }, (_, c) => <Txt key={c} x={ml + c * cw + cw / 2} y={11}>+{c}</Txt>)}
          {decades.map((d, r) => (
            <g key={d}>
              <Txt x={ml - 8} y={top + r * (ch + gap) + ch / 2 + 4} anchor="end" fill="var(--ink2)" mono={false} weight={600}>{d}s</Txt>
              {Array.from({ length: 10 }, (_, c) => {
                const i = years.indexOf(d + c);
                if (i < 0) return null;
                const v = kpi.values[i], op = 0.1 + 0.9 * ((v - lo) / (hi - lo));
                return (
                  <g key={c} onPointerMove={(e) => tip.show(e, String(years[i]), [`Load factor ${fmt(v, 1)}%`])} onPointerLeave={tip.hide}>
                    <rect x={ml + c * cw + gap / 2} y={top + r * (ch + gap)} width={cw - gap} height={ch} rx="4" fill="var(--c1)" opacity={op} />
                    <Txt x={ml + c * cw + cw / 2} y={top + r * (ch + gap) + ch / 2 + 4} fill={op > 0.55 ? "#fff" : "var(--ink)"} weight={600} mono={false} size={12}>{fmt(v, cw < 36 ? 0 : 1)}</Txt>
                  </g>
                );
              })}
            </g>
          ))}
        </svg>
      </div>
      <Legend>
        <span className="ramp"><i /> low {fmt(lo, 0)}%</span>
        <span>high {fmt(hi, 0)}%</span>
      </Legend>
    </>
  );
}
