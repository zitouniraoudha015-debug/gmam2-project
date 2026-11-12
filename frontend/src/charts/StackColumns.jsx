import { useWidth, useTip } from "../hooks";
import { Legend, YAxis, XYears, niceTicks, fmt, yearAt } from "./shared";

const COLORS = { Solar: "var(--c4)", Wind: "var(--c1)", Hydro: "var(--c3)", "Bio and other": "var(--peer)" };

/** Renewables share of generation, stacked by source, one column per year. */
export default function StackColumns({ years, extras }) {
  const [ref, W] = useWidth();
  const tip = useTip();
  const src = extras.renewable_sources;
  const names = Object.keys(src).filter((n) => Math.max(...src[n]) > 0);
  const n = years.length, H = 220, m = { l: 46, r: 12, t: 12, b: 24 }, iw = W - m.l - m.r, ih = H - m.t - m.b;
  const tot = years.map((_, i) => names.reduce((a, s) => a + src[s][i], 0));
  const tk = niceTicks(0, Math.max(...tot), 4), hi = tk.at(-1);
  const gw = iw / n, y = (v) => m.t + ih - (v / hi) * ih, x = (i) => m.l + gw * i + gw / 2;
  return (
    <>
      <div ref={ref}>
        <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label="Renewables share by source">
          <YAxis m={m} W={W} ih={ih} ticks={tk} lo={0} hi={hi} suffix="%" />
          <XYears years={years} x={x} H={H} />
          {years.map((_, i) => {
            let acc = 0;
            return names.map((nm) => {
              const v = src[nm][i];
              if (v <= 0) return null;
              const r = <rect key={`${i}-${nm}`} x={m.l + gw * i + 1.5} y={y(acc + v)} width={Math.max(2, gw - 3)} height={Math.max(0.5, y(acc) - y(acc + v))} fill={COLORS[nm]} />;
              acc += v;
              return r;
            });
          })}
          <rect x={m.l} y={m.t} width={iw} height={ih} fill="transparent"
            onPointerMove={(e) => { const i = yearAt(e, e.currentTarget.getBoundingClientRect(), n);
              tip.show(e, String(years[i]), [...names].reverse().map((nm) => `${nm} ${fmt(src[nm][i], 2)}%`).concat(`Total ${fmt(tot[i], 2)}%`)); }}
            onPointerLeave={tip.hide} />
        </svg>
      </div>
      <Legend items={names.map((nm) => ({ c: COLORS[nm], l: nm }))} />
    </>
  );
}
