import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { INDICATORS, THEMES, indicatorLabel, indicatorsByTheme, UNIT_FORMATS, formatValue, translateHighlight, ordinal,
  provenanceDate, provenanceLine, provenanceDetails } from './m3Display.ts';

const M3 = fileURLToPath(new URL('../../../data/models_output/m3/', import.meta.url));
function csv(path) {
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
  const [head, ...body] = rows;
  return body.filter(r => r.length === head.length).map(r => Object.fromEntries(head.map((h, i) => [h, r[i]])));
}

test('every indicator of the M3 files has a readable label and a theme (fails when a new one appears)', () => {
  const keys = new Set([
    ...csv('country_profiler/country_benchmark.csv').map(r => r.indicator),
    ...csv('country_similarity/group_profiles.csv').map(r => r.variable),
    ...csv('country_profiler/country_profiles.csv').filter(r => r.section === 'key_indicators').map(r => r.field)]);
  assert.ok(keys.size >= 38);
  for (const k of keys) {
    assert.ok(INDICATORS[k], `no label for indicator "${k}": add it to INDICATORS in m3Display.ts`);
    assert.ok(THEMES.includes(INDICATORS[k].theme), k);
    assert.ok(!INDICATORS[k].label.includes('_') && !/^[a-z]/.test(INDICATORS[k].label), `label of ${k}: ${INDICATORS[k].label}`);
  }
  const labels = Object.values(INDICATORS).map(i => i.label);
  assert.equal(new Set(labels).size, labels.length, 'labels must be unique');
  assert.equal(indicatorLabel('gas_share_electricity'), 'Gas share of electricity');
  assert.equal(indicatorLabel('some_new_indicator'), 'Some new indicator');   // never a raw code
});

test('indicators are grouped by theme', () => {
  const groups = indicatorsByTheme(Object.keys(INDICATORS));
  assert.deepEqual(groups.map(g => g.theme), [...THEMES]);
  assert.equal(groups.reduce((n, g) => n + g.keys.length, 0), Object.keys(INDICATORS).length);
  assert.deepEqual(indicatorsByTheme(['zzz_unknown']).map(g => g.theme), ['Other']);
});

test('every unit of the data has a format; rounding follows the unit', () => {
  for (const r of csv('country_profiler/country_benchmark.csv')) assert.ok(UNIT_FORMATS[r.unit], `no format for unit "${r.unit}"`);
  assert.equal(formatValue(9440.422786, 'kWh_per_person'), '9,440 kWh per person');
  assert.equal(formatValue(98.2012, 'percent_of_generation'), '98.2 %');
  assert.equal(formatValue(0.439422, 'kWh_per_constant_usd'), '0.44 kWh per constant USD');
  assert.equal(formatValue(566.66, 'gCO2_per_kWh'), '567 gCO₂/kWh');
  assert.equal(formatValue(NaN, 'TWh'), '—');
  assert.equal(formatValue(3, 'new_unit'), '3.00 new unit');
});

test('profile highlights are translated for every country, or hidden', () => {
  const p = csv('country_profiler/country_profiles.csv');
  const keyByLabel = Object.fromEntries(p.filter(r => r.section === 'key_indicators').map(r => [r.label, r.field]));
  const highlights = p.filter(r => r.section === 'highlights');
  assert.ok(highlights.length > 0);
  for (const r of highlights) {
    const en = translateHighlight(r.label, r.text, keyByLabel);
    assert.ok(en, `highlight not translated: ${r.country} ${r.text}`);
    assert.ok(!/[àâçéèêîôûœ]|plus faible|plus élev/.test(en), en);
  }
  assert.equal(translateHighlight("Énergie primaire par habitant", "L'énergie primaire par habitant : la 2e plus faible des 14 pays (moyenne 2010-2024)", { 'Énergie primaire par habitant': 'primary_energy_per_capita' }),
    'Primary energy per capita: 2nd lowest of 14 countries (2010–2024 average)');
  assert.equal(translateHighlight('X', 'bla', {}), null);
  assert.deepEqual([1, 2, 3, 4, 11, 12, 13, 21, 22].map(ordinal), ['1st', '2nd', '3rd', '4th', '11th', '12th', '13th', '21st', '22nd']);
});

test('provenance line: date from the run id, else from the file; details in the tooltip', () => {
  assert.equal(provenanceDate('m3-20261203T193109Z-2186a691', '2026-12-05T10:00:00Z'), '3 Dec 2026');
  assert.equal(provenanceDate('m3c-2186a6913499', '2026-12-05T10:00:00Z'), '5 Dec 2026');
  assert.equal(provenanceDate('m3c-2186a6913499', undefined), '');
  assert.equal(provenanceLine({ run_id: 'm3-20261203T193109Z-2186a691' }), 'Source: M3 model · results of 3 Dec 2026');
  assert.equal(provenanceLine({}), 'Source: M3 model');
  const d = provenanceDetails({ run_id: 'r1', dataset_version: 'd1', model_version: 'm1', status: 'SUCCEEDED' }, 'f.csv');
  assert.equal(d, 'File: f.csv\nRun: r1\nDataset: d1\nModel: m1\nStatus: SUCCEEDED');
});
