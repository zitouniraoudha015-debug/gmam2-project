import test from 'node:test';
import assert from 'node:assert/strict';
import { fileName, otherVerifiedLevers, rankLabel, changeParts } from './m3References.ts';

const rows = [
  { country: 'MAR', lever: 'renewables_acceleration', status: 'VERIFIED' },
  { country: 'MAR', lever: 'efficiency', status: 'REJECTED' },
  { country: 'MAR', lever: 'gas_dependence', status: 'CANDIDATE' },
  { country: 'JOR', lever: 'renewables_acceleration', status: 'VERIFIED' },
];
test('remains-verified mention lists the other VERIFIED levers of the same country', () => {
  assert.deepEqual(otherVerifiedLevers(rows, rows[1]), ['renewables_acceleration']);
});
test('remains-verified mention is absent when the country has no other VERIFIED lever', () => {
  const onlyRejected = rows.filter(r => r.country !== 'MAR' || r.lever === 'efficiency');
  assert.deepEqual(otherVerifiedLevers(onlyRejected, rows[1]), []);
  assert.deepEqual(otherVerifiedLevers(rows, rows[3]), []);          // JOR: its own lever does not count
  assert.deepEqual(otherVerifiedLevers([rows[1], rows[2]], rows[1]), []); // CANDIDATE is not VERIFIED
});
test('file name only, never a Windows path', () => {
  assert.equal(fileName(['data', 'models_output', 'm3', 'country_references', 'country_references.csv'].join(String.fromCharCode(92))), 'country_references.csv');
  assert.equal(fileName('a/b/c.csv'), 'c.csv');
  assert.equal(fileName(''), '');
});
test('rank carries its measure', () => {
  assert.equal(rankLabel('1', 13, 'structural'), '#1 of 13 · structural');
  assert.equal(rankLabel('3', 13, 'trajectory'), '#3 of 13 · trajectory');
  assert.equal(rankLabel('3', 0, 'trajectory'), '#3 · trajectory');
});
test('shares: points first, % hidden below a starting value of 2', () => {
  const a = changeParts(10, 33.6, 'percent_of_generation');
  assert.ok(Math.abs(a.points - 23.6) < 1e-9 && a.showPct);
  assert.equal(changeParts(1.5, 9, 'percent_of_generation').showPct, false);
  assert.equal(changeParts(2, 9, 'percent_of_generation').showPct, true);
  const b = changeParts(0.38, 0.49, 'kWh_per_constant_usd');
  assert.ok(Number.isNaN(b.points) && b.showPct);
});
