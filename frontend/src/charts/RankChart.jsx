import { useWidth, useTip } from "../hooks";
import { Legend, Txt, fmt } from "./shared";

/** Horizontal ranking bars: Tunisia against comparator countries, lowest first. */
export default function RankChart({ extras }) {
  const [ref, W] = useWidth();
  const tip = useTip();
  const rows = [...extras.peers].sort((a, b) => a.value - b.value);
  const pos = rows.findIndex((r) => r.name === "Tunisia") + 1;
  const rh = 21, H = rows.length * rh + 6, ml = 86, mr = 70, mx = Math.max(...rows.map((r) => r.value));
  return (
    <>
      <div ref={ref}>
        <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label="Carbon intensity, Tunisia and peers">
          {rows.map((r, i) => {
            const y = 3 + i * rh, w = ((W - ml - mr) * r.value) / mx, hl = r.name === "Tunisia";
            return (
              <g key={r.name} onPointerMove={(e) => tip.show(e, r.name, [`${fmt(r.value, 0)} g CO₂/kWh, ${r.year}`])} onPointerLeave={tip.hide}>
                <Txt x={ml - 8} y={y + 14} anchor="end" fill="var(--ink)" mono={false} size={12} weight={hl ? 700 : 400}>{r.name}</Txt>
                <rect x={ml} y={y + 2} width={w} height={rh - 6} rx="2" fill={hl ? "var(--c2)" : "var(--peer)"} />
                <Txt x={ml + w + 6} y={y + 14} anchor="start" fill="var(--ink)" size={11.5} weight={hl ? 700 : 400}>{fmt(r.value, 0)}{r.year < 2025 ? ` (${r.year})` : ""}</Txt>
              </g>
            );
          })}
        </svg>
      </div>
      <Legend><span>Tunisia ranks <b>{pos}</b> of {rows.length} (1 = lowest CO₂ per kWh)</span></Legend>
    </>
  );
}
