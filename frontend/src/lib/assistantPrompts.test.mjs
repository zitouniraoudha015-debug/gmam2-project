import test from 'node:test';
import assert from 'node:assert/strict';
import { promptsFor } from './assistantPrompts.ts';

test('each page has its own 2-3 questions', () => {
  const paths = ['/', '/prediction-engine/forecast', '/prediction-engine/anomalies', '/prediction-engine/benchmark',
    '/prediction-engine/optimization', '/reports', '/data-results'];
  for (const path of paths) assert.ok([2, 3].includes(promptsFor(path).length), path);
  assert.equal(new Set(paths.map((p) => promptsFor(p).join('|'))).size, paths.length);
});

test('trailing slash and unknown pages', () => {
  assert.deepEqual(promptsFor('/reports/'), promptsFor('/reports'));
  assert.deepEqual(promptsFor('/prediction-engine'), promptsFor('/'));
});
