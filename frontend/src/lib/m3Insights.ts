// Pure helpers of the M3 page that turn loaded CSV rows into plain-English sentences and small structures.
// No React here, so everything can be tested with `node --test`. Every sentence is computed from the rows
// it receives; when the data it needs is missing the function returns '' (the page then shows nothing).
export type Row = Record<string, string | null | undefined>;
const text = (r: Row, k: string) => (r[k] ?? '').trim();
const num = (r: Row, k: string) => { const v = text(r, k); const n = Number(v.replace(',', '.')); return v !== '' && Number.isFinite(n) ? n : NaN; };
const isTrue = (v: string) => v === 'True' || v === 'true';
const fixed = (x: number, d: number) => x.toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d });
const signed = (x: number, d = 2) => `${x > 0 ? '+' : x < 0 ? '−' : ''}${fixed(Math.abs(x), d)}`;
export const joinList = (xs: string[]) => xs.length <= 1 ? xs.join('') : `${xs.slice(0, -1).join(', ')} and ${xs[xs.length - 1]}`;
const plural = (n: number, one: string, many: string) => n === 1 ? one : many;

// ---------- #19 cluster descriptions (French source text -> English) ----------
export const GROUP_PHRASES: Record<string, string> = {
  'PIB par habitant': 'GDP per capita',
  "intensité CO₂ de l'électricité": 'power-sector CO₂ intensity',
  "demande d'électricité par habitant": 'electricity demand per capita',
  "part du gaz dans l'électricité": 'gas share of electricity',
  'part de population urbaine': 'urban population share',
  "part des renouvelables dans l'électricité": 'renewables share of electricity',
};
// Returns null when any phrase has no translation: the page then hides the sentence instead of showing French.
export function translateGroupDescription(fr: string | null | undefined): string | null {
  const parts = (fr ?? '').replaceAll('’', "'").split(';').map(s => s.trim()).filter(Boolean);
  if (!parts.length) return null;
  const out: string[] = [];
  for (const part of parts) {
    const m = /^(.*) (au-dessus|en dessous) de la moyenne$/.exec(part);
    const name = m ? GROUP_PHRASES[m[1]] : undefined;
    if (!m || !name) return null;
    out.push(`${name} ${m[2] === 'au-dessus' ? 'above' : 'below'} average`);
  }
  return out.join('; ').replace(/^./, c => c.toUpperCase());
}

// ---------- #8 one sentence per tab ----------
export function clusterSentence(clusters: Row[], country: string, nameOf: (iso: string) => string): string {
  const sel = clusters.find(r => text(r, 'country') === country);
  if (!sel || !text(sel, 'group')) return '';
  const group = text(sel, 'group');
  const mates = clusters.filter(r => text(r, 'group') === group && text(r, 'country') !== country).length;
  const stability = num(sel, 'stability');
  let out = `${nameOf(country)} is in cluster ${group}, with ${mates} other ${plural(mates, 'country', 'countries')}${Number.isFinite(stability) ? `; its stability score is ${fixed(stability, 3)}` : ''}.`;
  const others = Array.from(new Set(clusters.map(r => text(r, 'group')).filter(g => g && g !== group))).sort();
  const members = (g: string) => joinList(clusters.filter(r => text(r, 'group') === g).map(r => nameOf(text(r, 'country'))));
  if (others.length === 1) out += ` The other cluster, ${others[0]}, groups ${members(others[0])}.`;
  else if (others.length > 1) out += ` Other clusters: ${others.map(g => `${g} (${members(g)})`).join('; ')}.`;
  return out;
}

// rows = the indicator's rows of country_benchmark.csv (one per country); rank 1 = highest value.
export function profileSentence(indicatorLabel: string, rows: Row[], nameOf: (iso: string) => string, format: (value: number, unit: string) => string): string {
  const tun = rows.find(r => text(r, 'country') === 'TUN');
  const valid = rows.filter(r => Number.isFinite(num(r, 'rank_high_to_low')));
  if (!tun || !valid.length || !Number.isFinite(num(tun, 'rank_high_to_low'))) return '';
  // Highest / lowest by value (ties are said, never hidden: several countries can share the same value).
  const value = (r: Row) => num(r, 'mean_window');
  const withValue = valid.filter(r => Number.isFinite(value(r)));
  const extreme = (pick: (a: number, b: number) => number) => {
    const best = withValue.map(value).reduce((a, b) => pick(a, b));
    const holders = withValue.filter(r => value(r) === best);
    const unit = text(holders[0], 'unit');
    return holders.length === 1 ? `${nameOf(text(holders[0], 'country'))} (${format(best, unit)})` : `${holders.length} countries share ${format(best, unit)}`;
  };
  if (!withValue.length) return '';
  const window = text(tun, 'window_start') && text(tun, 'window_end') ? `${text(tun, 'window_start')}–${text(tun, 'window_end')} ` : '';
  const n = num(tun, 'n_countries') || valid.length;
  const tied = valid.filter(r => text(r, 'rank_high_to_low') === text(tun, 'rank_high_to_low')).length - 1;
  return `${indicatorLabel}: Tunisia ranks ${text(tun, 'rank_high_to_low')} of ${n}${tied > 0 ? ` (tied with ${tied} ${plural(tied, 'other country', 'other countries')})` : ''}, rank 1 = highest; its ${window}average is ${format(value(tun), text(tun, 'unit'))}. `
    + `Highest: ${extreme(Math.max)}; lowest: ${extreme(Math.min)}.`;
}

// The two top-5 lists of the similarity ranking (Tunisia itself excluded), and what they share.
export function similarityGroups(ranking: Row[]) {
  const rows = ranking.filter(r => text(r, 'country') !== 'TUN');
  const top = (m: string) => rows.filter(r => text(r, 'measure') === m && isTrue(text(r, 'in_top5')))
    .sort((a, b) => num(a, 'rank') - num(b, 'rank')).map(r => text(r, 'country'));
  const structural = top('structural'), trajectory = top('trajectory');
  const find = (m: string, c: string) => rows.find(r => text(r, 'measure') === m && text(r, 'country') === c);
  return {
    structural, trajectory,
    both: structural.filter(c => trajectory.includes(c)),
    structureOnly: structural.filter(c => !trajectory.includes(c)),
    trajectoryOnly: trajectory.filter(c => !structural.includes(c)),
    rank: (m: string, c: string) => { const r = find(m, c); return r ? text(r, 'rank') : ''; },
    stability: (m: string, c: string) => { const r = find(m, c); return r ? text(r, 'top5_share_tests') : ''; },
  };
}
export function similaritySentence(ranking: Row[], nameOf: (iso: string) => string): string {
  const g = similarityGroups(ranking);
  if (!g.structural.length || !g.trajectory.length) return '';
  const names = (xs: string[]) => xs.map(nameOf).join(', ');
  return `Top 5 by structure: ${names(g.structural)}. Top 5 by trajectory: ${names(g.trajectory)}. `
    + (g.both.length ? `In both top 5: ${joinList(g.both.map(nameOf))}.` : 'No country is in both top 5.');
}

export const SHOCK_CLASS_WORDS: Record<string, string> = { national: 'national', global: 'global', partiel: 'partial', partial: 'partial', tunisia_stable: 'within trend' };
export const isRetained = (r: Row) => isTrue(text(r, 'configuration_retenue'));
// retained = rows of shocks_stability.csv with configuration_retenue = True (one per shock year).
export function shockSentence(retained: Row[]): string {
  const parts = retained.slice().sort((a, b) => num(a, 'annee_choc') - num(b, 'annee_choc')).map(r => {
    const year = text(r, 'annee_choc'), cls = text(r, 'classification'), gap = `${signed(num(r, 'tunisie_ecart_pct'))} %`;
    const n = num(r, 'n_pays'), up = num(r, 'n_hausse'), down = num(r, 'n_baisse');
    const rose = text(r, 'tunisie_sens') === 'hausse';
    const sameOthers = (rose ? up : down) - 1, oppositeOthers = rose ? down : up, others = n - 1;   // counts in the file include Tunisia itself
    const verb = rose ? 'rose' : 'fell', otherVerb = rose ? 'fell' : 'rose';
    if (!year || !Number.isFinite(n)) return '';
    if (cls === 'national') return `${year}: national shock (Tunisia ${gap}; only Tunisia ${verb}, while ${oppositeOthers} of the ${others} other countries ${otherVerb})`;
    if (cls === 'global') return `${year}: global shock (Tunisia ${gap}; ${sameOthers} of the ${others} other countries ${verb} too)`;
    if (cls === 'tunisia_stable') return `${year}: Tunisia within trend (${gap})`;
    return `${year}: partial shock (Tunisia ${gap}; ${sameOthers} of the ${others} other countries moved the same way)`;
  }).filter(Boolean);
  return parts.length ? `${parts.join('; ')}.` : '';
}

// rows = the forecast rows already filtered for the selected country, granularity, horizon and scope.
export function forecastSentence(context: string, rows: Row[], methodOf: (m: string) => string): string {
  const best = rows.find(r => isTrue(text(r, 'best_true_forecast')));
  const naive = rows.find(r => isTrue(text(r, 'is_reference')));
  if (!rows.length) return '';
  if (!best) return `For ${context}, no method is flagged as the best true forecast.`;
  const method = methodOf(text(best, 'methode') || text(best, 'method'));
  const mase = num(best, 'MASE'), rel = num(best, 'mase_vs_reference'), naiveMase = naive ? num(naive, 'MASE') : NaN;
  if (isTrue(text(best, 'is_reference')) || !(rel < 1)) return `For ${context}, the naive method is the best true forecast (MASE ${fixed(mase, 2)}): no other method has a lower error.`;
  return `For ${context}, the best true forecast is ${method}: ${fixed((1 - rel) * 100, 0)} % lower error than the naive method (relative MASE ${fixed(rel, 2)}; MASE ${fixed(mase, 2)} against ${Number.isFinite(naiveMase) ? fixed(naiveMase, 2) : 'n/a'} for the naive method).`;
}

export function referencesSentence(refs: Row[]): string {
  if (!refs.length) return '';
  const count = (s: string) => refs.filter(r => text(r, 'status') === s).length;
  const countries = new Set(refs.map(r => text(r, 'country')).filter(Boolean)).size;
  const levers = new Set(refs.map(r => text(r, 'lever')).filter(Boolean)).size;
  const parts = [[count('VERIFIED'), 'verified'], [count('REJECTED'), 'rejected'], [count('CANDIDATE'), 'not yet decided']]
    .filter(([n]) => (n as number) > 0).map(([n, label]) => `${n} ${label}`);
  return `${refs.length} references from ${countries} ${plural(countries, 'country', 'countries')} across ${levers} ${plural(levers, 'lever', 'levers')}: ${joinList(parts)}.`;
}

// ---------- #7 robustness of the shock classification ----------
export type StabilityYear = { year: string; total: number; counts: { cls: string; count: number }[]; retained: string;
  methods: { method: string; cells: { threshold: number; cls: string; retained: boolean }[] }[] };
export function stabilityByYear(rows: Row[]): StabilityYear[] {
  const years = Array.from(new Set(rows.map(r => text(r, 'annee_choc')).filter(Boolean))).sort();
  return years.map(year => {
    const mine = rows.filter(r => text(r, 'annee_choc') === year);
    const tally = new Map<string, number>();
    for (const r of mine) tally.set(text(r, 'classification'), (tally.get(text(r, 'classification')) ?? 0) + 1);
    const methods = Array.from(new Set(mine.map(r => text(r, 'methode_tendance')))).map(method => ({
      method,
      cells: mine.filter(r => text(r, 'methode_tendance') === method)
        .sort((a, b) => num(a, 'seuil_pct') - num(b, 'seuil_pct'))
        .map(r => ({ threshold: num(r, 'seuil_pct'), cls: text(r, 'classification'), retained: isRetained(r) })),
    }));
    const retained = mine.find(isRetained);
    return { year, total: mine.length, retained: retained ? text(retained, 'classification') : '',
      counts: Array.from(tally, ([cls, count]) => ({ cls, count })).sort((a, b) => b.count - a.count), methods };
  });
}
// "2009: national in 6 of 8 configurations, within trend in 2 of 8."
export function robustnessSentence(y: StabilityYear): string {
  const parts = y.counts.map((c, i) => `${SHOCK_CLASS_WORDS[c.cls] ?? c.cls} in ${c.count} of ${y.total}${i === 0 ? ` ${plural(y.total, 'configuration', 'configurations')}` : ''}`);
  return `${y.year}: ${parts.join(', ')}.`;
}

// ---------- #6 the same shock across countries ----------
// rows = shocks_global_vs_national.csv, retained configuration, one shock year (one row per country).
export function shockAcrossCounts(rows: Row[]) {
  const count = (s: string) => rows.filter(r => text(r, 'sens_ecart') === s).length;
  return { total: rows.length, fell: count('baisse'), rose: count('hausse'), within: count('stable') };
}
