// Pure helpers of the "Reference Countries" tab (no React): kept apart so that they can be tested with `node --test`.
export type RefRow = Record<string, string | null | undefined>;
const text = (row: RefRow, name: string) => (row[name] ?? '').trim();

// Windows or POSIX path -> file name only (the UI never shows a folder path).
export const fileName = (path: string | null | undefined): string => (path ?? '').replaceAll(String.fromCharCode(92), '/').split('/').filter(Boolean).pop() ?? '';

// Levers (other than the row's own) for which the same country is VERIFIED in the file, in file order.
// Empty when there are none: the "remains verified for" mention must then not be shown at all.
export function otherVerifiedLevers(rows: RefRow[], row: RefRow): string[] {
  const own = text(row, 'lever'), country = text(row, 'country');
  const levers: string[] = [];
  for (const r of rows) {
    const lever = text(r, 'lever');
    if (text(r, 'country') === country && text(r, 'status') === 'VERIFIED' && lever && lever !== own && !levers.includes(lever)) levers.push(lever);
  }
  return levers;
}

// "#1 of 13 · structural". The " of N" part is dropped when the number of compared countries is unknown.
export const rankLabel = (rank: string, compared: number, measure: string): string =>
  `#${rank}${compared ? ` of ${compared}` : ''}${measure ? ` · ${measure}` : ''}`;

// Change between two values. Shares (unit "percent…") give percentage points first; the relative % is secondary
// and hidden when the starting value is below 2 (it would be huge and meaningless). Other units show the % only.
export function changeParts(start: number, end: number, unit: string | null | undefined) {
  const delta = end - start;
  const isShare = (unit ?? '').startsWith('percent');
  const pct = start !== 0 ? (delta / Math.abs(start)) * 100 : NaN;
  const points = isShare ? delta : NaN;
  const showPct = Number.isFinite(pct) && (!isShare || Math.abs(start) >= 2);
  return { delta, points, pct, showPct };
}
