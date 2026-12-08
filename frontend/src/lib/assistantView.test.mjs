import test from 'node:test';
import assert from 'node:assert/strict';
import { isRagResponse, rowFields, toView } from './assistantView.ts';

// Hand-written test inputs in the shape of RAGAssistant.ask(); never shown in the app.
const chunk = (id, page = null) => ({
  chunk_id: id, file_path: `dir/${id}.csv`, category: 'data', line_start: 4, line_end: 4,
  text: `dir/${id}.csv:4\nyear=2000 | value=1`, document_id: id, document_name: `${id}.csv`,
  reporting_years: [2000], publication_year: null, entity: '', page_number: page, source: `C:/x/${id}.csv`,
});
const reference = (number, id) => ({
  number, chunk_id: id, document_name: `${id}.csv`, file_path: `dir/${id}.csv`,
  line_start: 4, line_end: 4, reporting_years: [2000], source: `C:/x/${id}.csv`,
});
const base = {
  categories: ['data'], model: 'm', missing_years: [], closest_available_years: {},
  query_analysis: {
    years: [], anomaly_dates: [], anomaly_severity: '', anomaly_type: '', year_range: null,
    entities: [], keywords: [], intent: 'lookup', categories: ['data'],
  },
  retrieval: { embeddings_used: true, warning: null },
};
const full = (answer, ids = ['a', 'b']) => ({
  ...base, answer, sources: ids.map((id) => chunk(id)),
  references: ids.map((id, i) => reference(i + 1, id)), context_chunk_ids: ids,
});

test('the current backend stub is not a RAG response', () => {
  assert.equal(isRagResponse({ answer: 'x', citations: [], demo: true, status: 'NEEDS_SOURCES' }), false);
  assert.equal(toView({ answer: 'x', citations: [], status: 'NEEDS_SOURCES' }).kind, 'not_connected');
});

test('citation markers stay in Markdown and the appended References block is removed', () => {
  const view = toView(full('One [C2]. Two [C1, C2].\n\nReferences:\n[1] a.csv (line 4) - C:/x/a.csv'));
  assert.equal(view.kind, 'answer');
  assert.equal(view.markdown, 'One [C2]. Two [C1, C2].');
  assert.deepEqual(view.sources.map((s) => [s.number, s.cited]), [[1, true], [2, true]]);
});

test('a citation number with no reference stays plain text', () => {
  const view = toView(full('One [C9].'));
  assert.equal(view.markdown, 'One [C9].');
  assert.equal(view.sources.some((s) => s.cited), false);
});

test('excerpt drops the path:line prefix and uses page only when the RAG gives one', () => {
  const view = toView(full('x [C1]', ['a']));
  assert.equal(view.sources[0].excerpt, 'year=2000 | value=1');
  assert.equal(view.sources[0].location, 'line 4');
  const paged = full('x [C1]', ['a']);
  paged.sources = [chunk('a', 12)];
  assert.equal(toView(paged).sources[0].location, 'page 12');
});

test('no retrieved passages gives an empty source list', () => {
  const view = toView(full('General answer.', []));
  assert.equal(view.kind, 'answer');
  assert.deepEqual(view.sources, []);
});

test('model fallback keeps passages and hides the checkpoint path', () => {
  const view = toView({ ...base, answer: 'All configured OpenRouter models are unavailable.', checkpoint: 'C:/s.md', sources: [chunk('a')] });
  assert.equal(view.kind, 'model_unavailable');
  assert.equal(view.sources.length, 1);
  assert.equal(JSON.stringify(view).includes('C:/'), false);
});

test('missing years are paired with the closest year (JSON string keys)', () => {
  const view = toView({ ...full('x', []), missing_years: [2030, 1900], closest_available_years: { '2030': 2025, '1900': null } });
  assert.deepEqual(view.missingYears, [{ year: 2030, closest: 2025 }, { year: 1900, closest: null }]);
});

test('key=value rows become labelled items, unit joined to value', () => {
  assert.deepEqual(rowFields('year=2023 | criteria=Sample production | value=111 | unit=GWh'), [
    { label: 'Year', value: '2023' }, { label: 'Value', value: '111 GWh' }, { label: 'Criteria', value: 'Sample production' },
  ]);
  assert.deepEqual(rowFields('data_year=2000 | note=a=b'), [{ label: 'Data year', value: '2000' }, { label: 'Note', value: 'a=b' }]);
  assert.deepEqual(rowFields('unit=GWh'), [{ label: 'Unit', value: 'GWh' }]);
});

test('ordinary text is not turned into items', () => {
  assert.equal(rowFields('Production rose in 2000.'), null);
  assert.equal(rowFields('x = 1'), null);
  assert.equal(rowFields('| a | b |'), null);
});

// Shape of IntentAssistant.answer(): no query_analysis or missing_years.
const direct = (intent, answer) => ({
  answer, intent, model: intent === 'off_topic' ? null : 'm', sources: [], references: [],
  retrieval: { skipped: true, embeddings_used: false },
});

test('direct answers (no retrieval) are read without crashing', () => {
  for (const [intent, basis] of [['general_conversation', 'chat'], ['off_topic', 'chat'], ['general_knowledge', 'general']]) {
    const view = toView(direct(intent, 'Hello.'));
    assert.equal(view.kind, 'answer', intent);
    assert.equal(view.basis, basis, intent);
    assert.deepEqual(view.missingYears, []);
    assert.deepEqual(view.sources, []);
  }
});

test('evidence answers are document-based, with or without intent', () => {
  assert.equal(toView(full('x [C1]')).basis, 'documents');
  assert.equal(toView({ ...full('x [C1]'), intent: 'rag' }).basis, 'documents');
});

test('a retrieval warning is flagged without exposing its text', () => {
  const view = toView({ ...full('x'), retrieval: { embeddings_used: false, warning: 'failed at C:/x' } });
  assert.equal(view.keywordOnly, true);
  assert.equal(JSON.stringify(view).includes('C:/'), false);
  assert.equal(toView({ ...full('x'), retrieval: { embeddings_used: true, warning: null } }).keywordOnly, false);
});

test('Markdown preserves headings, bold text, lists and tables', () => {
  const markdown = '## Title\n\n- **Finding:** 1 GWh [C1]\n\n| Year | Demand |\n| --- | --- |\n| 2024 | 1 GWh |';
  const view = toView(full(markdown));
  assert.equal(view.markdown, markdown);
  assert.equal(view.sources[0].cited, true);
});

test('citation examples inside code do not mark a source as used', () => {
  assert.equal(toView(full('Use `[C1]` as a placeholder.')).sources[0].cited, false);
});
