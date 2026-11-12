import { useWidth, useTip } from "../hooks";
import { Legend, YAxis, Txt, niceTicks, fmt } from "./shared";

/** GDP (x) against electricity demand (y), one dot per year, joined in time order. */
export default function ConnectedScatter({ kpi, years, extras }) {
  const [ref, W] = useWidth();
  const tip = useTip();
  const { gdp_bn_usd: gdp, demand_twh: dem } = extras.intensity_path;
  const H = 260, m = { l: 46, r: 16, t: 22, b: 38 }, iw = W - m.l - m.r, ih = H - m.t - m.b;
  const tx = niceTicks(Math.min(...gdp) * 0.98, Math.max(...gdp), 5), ty = niceTicks(0, Math.max(...dem), 5);
  const [xlo, xhi, ylo, yhi] = [tx[0], tx.at(-1), ty[0], ty.at(-1)];
  const X = (v) => m.l + ((v - xlo) / (xhi - xlo)) * iw, Y = (v) => m.t + ih - ((v - ylo) / (yhi - ylo)) * ih;
  const slope = dem[0] / gdp[0], xe = Math.min(xhi, yhi / slope);
  const labels = [[2000, -8, 14, "end"], [2010, 8, 14, "start"], [2020, -8, 16, "end"], [2025, -8, -9, "end"]];
  const n = years.length;
  return (
    <>
      <div ref={ref}>
        <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label="Electricity demand against GDP, each year">
          <YAxis m={m} W={W} ih={ih} ticks={ty} lo={ylo} hi={yhi} />
          {tx.map((v) => (
            <g key={v}><line x1={X(v)} x2={X(v)} y1={m.t} y2={m.t + ih} stroke="var(--grid)" /><Txt x={X(v)} y={H - 20}>{fmt(v, 0)}</Txt></g>
          ))}
          <Txt x={m.l + iw / 2} y={H - 4} fill="var(--ink2)" mono={false}>GDP, billion US$ (constant 2015)</Txt>
          <Txt x={m.l - 6} y={11} anchor="end" size={10}>TWh</Txt>
          <line x1={X(xlo)} y1={Y(slope * xlo)} x2={X(xe)} y2={Y(slope * xe)} stroke="var(--ink3)" strokeDasharray="4 3" opacity=".8" />
          <path d={"M" + gdp.map((g, i) => `${X(g)},${Y(dem[i])}`).join("L")} fill="none" stroke="var(--c1)" strokeWidth="1.4" opacity=".55" />
          {gdp.map((g, i) => (
            <circle key={i} cx={X(g)} cy={Y(dem[i])} r={i === 0 || i === n - 1 ? 5 : 3.6} fill="var(--c1)" opacity={0.25 + (0.75 * i) / (n - 1)} stroke="var(--surface)"
              onPointerMove={(e) => tip.show(e, String(years[i]), [`GDP ${fmt(g, 1)} bn US$`, `Demand ${fmt(dem[i], 1)} TWh`, `${fmt(kpi.values[i], 0)} kWh per $1,000`])} onPointerLeave={tip.hide} />
          ))}
          {labels.map(([yr, dx, dy, a]) => {
            const i = years.indexOf(yr);
            return <Txt key={yr} x={X(gdp[i]) + dx} y={Y(dem[i]) + dy} anchor={a} fill="var(--ink)" weight={700} mono={false} size={12}>{yr}</Txt>;
          })}
        </svg>
      </div>
      <Legend items={[{ c: "var(--c1)", l: "Year (darker = later)" }, { c: "var(--ink3)", l: "2000 intensity (kWh per $)", o: 0.7 }]} />
    </>
  );
}
