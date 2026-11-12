export const fmt = (v, d = 0) =>
  v == null ? "–" : Number(v).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });

export function niceTicks(lo, hi, n) {
  const raw = (hi - lo) / n, p = 10 ** Math.floor(Math.log10(raw)), f = raw / p;
  const st = (f <= 1 ? 1 : f <= 2 ? 2 : f <= 2.5 ? 2.5 : f <= 5 ? 5 : 10) * p, t = [];
  for (let v = Math.floor(lo / st + 1e-9) * st; v <= Math.ceil(hi / st - 1e-9) * st + st * 0.01; v += st) t.push(+v.toFixed(8));
  return t;
}

export const Txt = ({ x, y, children, anchor = "middle", size = 11, fill = "var(--ink3)", mono = true, weight }) => (
  <text x={x} y={y} textAnchor={anchor} fontSize={size} fill={fill} fontWeight={weight} fontFamily={mono ? "var(--mono)" : undefined}>{children}</text>
);

export function YAxis({ m, W, ih, ticks, lo, hi, suffix = "" }) {
  return ticks.map((v) => {
    const y = m.t + ih - ((v - lo) / (hi - lo)) * ih;
    return (
      <g key={v}>
        <line x1={m.l} x2={W - m.r} y1={y} y2={y} stroke={v === 0 && lo < 0 ? "var(--ink3)" : "var(--grid)"} />
        <Txt x={m.l - 6} y={y + 4} anchor="end">{fmt(v, 0)}{suffix}</Txt>
      </g>
    );
  });
}

export const XYears = ({ years, x, H, step = 5 }) =>
  years.map((yr, i) => (yr % step === 0 ? <Txt key={yr} x={x(i)} y={H - 6}>{yr}</Txt> : null));

export const Legend = ({ items, children }) => (
  <div className="legend">
    {items?.map((i) => (
      <span key={i.l}><i style={{ background: i.c, opacity: i.o }} />{i.l}</span>
    ))}
    {children}
  </div>
);

/** Index of the year under the pointer for a chart whose hit area is `rect`. */
export const yearAt = (e, rect, n, edge = false) => {
  const t = (e.clientX - rect.left) / rect.width;
  return Math.min(n - 1, Math.max(0, edge ? Math.round(t * (n - 1)) : Math.floor(t * n)));
};
