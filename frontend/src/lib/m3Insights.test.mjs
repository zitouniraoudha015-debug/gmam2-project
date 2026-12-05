import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { translateGroupDescription, GROUP_PHRASES, similarityGroups, similaritySentence, shockSentence, forecastSentence,
  stabilityByYear, robustnessSentence, shockAcrossCounts, clusterSentence, profileSentence, referencesSentence, isRetained } from './m3Insights.ts';

const M3 = fileURLToPath(new URL('../../../data/models_output/m3/', import.meta.url));
function csv(path) {   // small CSV reader (quoted fields, doubled quotes)
  const src = readFileSync(M3 + path, 'utf8').replace(/^﻿/, '');
  const rows = []; let row = [], cell = '', quoted = false;
  for (let i = 0; i < src.length; i++) {
    const c = src[i];
    if (quoted) { if (c === '"' && src[i + 1] === '"') { cell += '"'; i++; } else if (c === '"') quoted = false; else cell += c; }
    else if (c === '"') quoted = true;
    else if (c === ',') { row.push(cell); cell = ''; }
    else if (c === '\n') { row.push(cell.replace(/\r$/, '')); rows.push(row); row = []; cell = ''; }
    else cell += c;
  }
  if (cell || row.length) { row.push(cell); rows.push(row); }
  const [head, ...body] = rows;
  return body.filter(r => r.length === head.length).map(r => Object.fromEntries(head.map((h, i) => [h, r[i]])));
}
const names = { TUN: 'Tunisia', EGY: 'Egypt', JOR: 'Jordan', THA: 'Thailand', MDA: 'Moldova', DZA: 'Algeria', MAR: 'Morocco', TUR: 'Turkiye', ITA: 'Italy', ESP: 'Spain', FRA: 'France' };
const nameOf = iso => names[iso] ?? iso;

test('cluster descriptions: every phrase of country_clusters.csv has an English translation', () => {
  for (const r of csv('country_similarity/country_clusters.csv'))
    for (const col of ['group_description_fr', 'group_k3_description_fr']) {
      const en = translateGroupDescription(r[col]);
      assert.ok(en, `${r.country} ${col}: no translation for "${r[col]}"`);
      assert.ok(!/[àâçéèêîôûœ]|au-dessus|en dessous/i.test(en), en);
    }
  assert.equal(translateGroupDescription("PIB par habitant en dessous de la moyenne; intensité CO₂ de l'électricité au-dessus de la moyenne"),
    'GDP per capita below average; power-sector CO₂ intensity above average');
  assert.equal(translateGroupDescription('phrase inconnue au-dessus de la moyenne'), null);   // unknown phrase: hidden, never French
  assert.equal(translateGroupDescription(''), null);
  assert.ok(Object.keys(GROUP_PHRASES).length >= 6);
});

test('similarity sentence lists the two real top-5 lists; "in both" is their intersection', () => {
  const ranking = csv('country_similarity/similarity_ranking.csv');
  const g = similarityGroups(ranking);
  for (const [m, list] of [['structural', g.structural], ['trajectory', g.trajectory]]) {
    assert.equal(list.length, 5);
    list.forEach((c, i) => assert.equal(Number(g.rank(m, c)), i + 1, `${m} ${c}`));
    const above = ranking.filter(r => r.measure === m && r.country !== 'TUN' && Number(r.rank) <= 5).map(r => r.country).sort();
    assert.deepEqual([...list].sort(), above);
  }
  assert.deepEqual(g.both, g.structural.filter(c => g.trajectory.includes(c)));
  const s = similaritySentence(ranking, nameOf);
  assert.match(s, /^Top 5 by structure: .*\. Top 5 by trajectory: .*\. (In both top 5: .*|No country is in both top 5)\.$/);
  for (const c of g.both) assert.ok(s.split('In both top 5:')[1].includes(nameOf(c)));
  assert.equal(similaritySentence([], nameOf), '');
});

test('shock sentence matches the retained rows of shocks_stability.csv', () => {
  const retained = csv('dynamic_benchmark/shocks_stability.csv').filter(isRetained);
  assert.equal(retained.length, 3);
  const s = shockSentence(retained);
  for (const r of retained) {
    assert.ok(s.includes(`${r.annee_choc}: `));
    if (r.classification === 'national') assert.ok(s.includes('only Tunisia'), s);
    if (r.classification === 'tunisia_stable') assert.ok(s.includes(`${r.annee_choc}: Tunisia within trend`), s);
  }
  assert.equal(shockSentence([]), '');
  assert.equal(shockSentence([{ annee_choc: '2009', classification: 'national', tunisie_ecart_pct: '4.99', tunisie_sens: 'hausse', n_pays: '14', n_baisse: '12', n_hausse: '1' }]),
    '2009: national shock (Tunisia +4.99 %; only Tunisia rose, while 12 of the 13 other countries fell).');
  assert.equal(shockSentence([{ annee_choc: '2020', classification: 'global', tunisie_ecart_pct: '-6.64', tunisie_sens: 'baisse', n_pays: '14', n_baisse: '11', n_hausse: '1' }]),
    '2020: global shock (Tunisia −6.64 %; 10 of the 13 other countries fell too).');
});

test('shock sentence counts agree with the per-country file (Tunisia excluded from "other countries")', () => {
  const perCountry = csv('dynamic_benchmark/shocks_global_vs_national.csv').filter(isRetained);
  for (const r of csv('dynamic_benchmark/shocks_stability.csv').filter(isRetained)) {
    const others = perCountry.filter(p => p.annee_choc === r.annee_choc && p.pays !== 'TUN');
    const tun = perCountry.find(p => p.annee_choc === r.annee_choc && p.pays === 'TUN');
    const s = shockSentence([r]);
    assert.ok(s.includes(`of the ${others.length} other countries`) || r.classification === 'tunisia_stable', s);
    const same = others.filter(p => p.sens_ecart === tun.sens_ecart).length, opposite = others.filter(p => p.sens_ecart !== tun.sens_ecart && p.sens_ecart !== 'stable').length;
    if (r.classification === 'global') assert.ok(s.includes(`${same} of the ${others.length} other countries`), s);
    if (r.classification === 'national') assert.ok(s.includes(`while ${opposite} of the ${others.length} other countries`), s);
  }
});

test('forecast sentence: the % is 1 - relative MASE and agrees with the MASE columns', () => {
  const rows = csv('dynamic_benchmark/benchmark_forecast_errors.csv')
    .filter(r => r.pays === 'TUN' && r.granularite === 'annuel' && r.horizon === '1' && r.perimetre === 'toutes_annees' && r.is_true_forecast === 'True');
  const best = rows.find(r => r.best_true_forecast === 'True'), naive = rows.find(r => r.is_reference === 'True');
  const s = forecastSentence('Tunisia (annual, 1-year horizon, all years)', rows, m => `<${m}>`);
  const pct = Math.round((1 - Number(best.MASE) / Number(naive.MASE)) * 100);   // independent of mase_vs_reference
  assert.ok(s.includes(`${pct} % lower error than the naive method`), s);
  assert.ok(s.includes(`relative MASE ${Number(best.mase_vs_reference).toFixed(2)}`), s);
  assert.ok(s.includes(`MASE ${Number(best.MASE).toFixed(2)} against ${Number(naive.MASE).toFixed(2)}`), s);
  assert.equal(forecastSentence('x', [], m => m), '');
  assert.match(forecastSentence('x', [{ methode: 'naif', is_reference: 'True', best_true_forecast: 'True', MASE: '1.1', mase_vs_reference: '1' }], m => m), /naive method is the best true forecast/);
});

test('robustness: counts per classification add up and the retained cell is found', () => {
  const years = stabilityByYear(csv('dynamic_benchmark/shocks_stability.csv'));
  assert.deepEqual(years.map(y => y.year), ['2009', '2020', '2022']);
  for (const y of years) {
    assert.equal(y.counts.reduce((a, c) => a + c.count, 0), y.total);
    assert.equal(y.methods.flatMap(m => m.cells).filter(c => c.retained).length, 1);
    assert.match(robustnessSentence(y), new RegExp(`^${y.year}: .* in \\d+ of ${y.total} configurations`));
  }
  const synthetic = { year: '2009', total: 8, counts: [{ cls: 'national', count: 6 }, { cls: 'tunisia_stable', count: 2 }], retained: 'national', methods: [] };
  assert.equal(robustnessSentence(synthetic), '2009: national in 6 of 8 configurations, within trend in 2 of 8.');
  assert.equal(robustnessSentence({ ...synthetic, counts: [{ cls: 'global', count: 8 }] }), '2009: global in 8 of 8 configurations.');
});

test('shock across countries: counts follow sens_ecart', () => {
  const rows = csv('dynamic_benchmark/shocks_global_vs_national.csv').filter(r => isRetained(r) && r.annee_choc === '2009');
  const c = shockAcrossCounts(rows);
  assert.equal(c.total, 14);
  assert.equal(c.fell + c.rose + c.within, c.total);
});

test('cluster, profile and references sentences', () => {
  const clusters = csv('country_similarity/country_clusters.csv');
  const s = clusterSentence(clusters, 'TUN', nameOf);
  const g = clusters.find(r => r.country === 'TUN').group;
  const tun0 = clusters.find(r => r.country === 'TUN');
  assert.ok(s.startsWith(`Tunisia is in cluster ${g}, with ${clusters.filter(r => r.group === g).length - 1} other countries; its stability score is ${Number(tun0.stability).toFixed(3)}.`), s);
  assert.ok(s.includes('The other cluster, G2, groups Italy, Spain and France.'), s);
  const rows = csv('country_profiler/country_benchmark.csv').filter(r => r.indicator === 'electricity_intensity_of_gdp');
  const p = profileSentence('Electricity intensity of GDP', rows, nameOf, (v, u) => `${v.toFixed(2)} ${u}`);
  const tun = rows.find(r => r.country === 'TUN');
  assert.ok(p.includes(`Tunisia ranks ${tun.rank_high_to_low} of ${tun.n_countries}`), p);
  assert.equal(profileSentence('x', [], nameOf, v => String(v)), '');
  const tied = [{ country: 'TUN', rank_high_to_low: '3', n_countries: '4', mean_window: '0', unit: 'u' }, { country: 'EGY', rank_high_to_low: '3', n_countries: '4', mean_window: '0', unit: 'u' },
    { country: 'JOR', rank_high_to_low: '3', n_countries: '4', mean_window: '0', unit: 'u' }, { country: 'MAR', rank_high_to_low: '1', n_countries: '4', mean_window: '5', unit: 'u' }];
  const ts = profileSentence('X', tied, nameOf, v => v.toFixed(2));
  assert.ok(ts.includes('tied with 2 other countries') && ts.includes('Highest: Morocco (5.00)') && ts.includes('lowest: 3 countries share 0.00'), ts);
  const values = rows.map(r => Number(r.mean_window));   // highest / lowest are real extremes of the column
  assert.ok(p.includes(`(${Math.max(...values).toFixed(2)} `) && p.includes(`(${Math.min(...values).toFixed(2)} `), p);
  const refs = csv('country_references/country_references.csv');
  const r = referencesSentence(refs);
  assert.ok(r.startsWith(`${refs.length} references from `), r);
  assert.equal(referencesSentence([]), '');
});
