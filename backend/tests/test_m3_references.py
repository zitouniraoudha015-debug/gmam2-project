from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

# French column -> English column (role/distance_unit and the evidence texts have no _fr suffix)
REF_PAIRS = [('role', 'role_en'), ('distance_unit', 'distance_unit_en'),
             ('data_evidence_fr', 'data_evidence_en'), ('transfer_conditions_fr', 'transfer_conditions_en'),
             ('limits_fr', 'limits_en'), ('verified_scope_fr', 'verified_scope_en'),
             ('verification_todo_fr', 'verification_todo_en')]
EV_PAIRS = [('passage', 'passage_en'), ('supports', 'supports_en'), ('limit', 'limit_en'),
            ('printed_page', 'printed_page_en')]
LEVERS = {'renewables_acceleration', 'gas_dependence', 'efficiency',
          'interconnection_imports', 'integration_flexibility'}


def _items(name):
    r = client.get(f'/api/v1/m3/datasets/{name}')
    assert r.status_code == 200, r.text
    payload = r.json()
    assert payload['available'] is True and payload['demo'] is False
    return payload['items']


def test_m3_references_dataset_is_served():
    refs = _items('references')
    assert refs and len(refs) == len({r['reference_id'] for r in refs})
    assert {r['lever'] for r in refs} <= LEVERS
    assert {r['status'] for r in refs} <= {'VERIFIED', 'REJECTED', 'CANDIDATE'}
    assert {r['run_status'] for r in refs} <= {'PARTIAL', 'SUCCEEDED'}


def test_m3_run_status_is_a_single_value_for_the_file():
    # the footer shows run_status (one value), never the per-row `status` column
    assert len({r['run_status'] for r in _items('references')}) == 1


def test_m3_rejected_reference_is_not_hidden():
    refs = _items('references')
    rejected = [r for r in refs if r['status'] == 'REJECTED']
    assert rejected, 'a REJECTED row must stay visible'
    assert all(r['verified_scope_en'] for r in rejected)


def test_m3_reference_evidence_links_resolve():
    refs, evidence = _items('references'), _items('reference_evidence')
    ids = {e['evidence_id'] for e in evidence}
    for r in refs:
        for field in ('evidence_id', 'context_evidence_id'):
            for evidence_id in (r.get(field) or '').split(';'):
                if evidence_id:
                    assert evidence_id in ids, f"{r['reference_id']} cites unknown {evidence_id}"


def test_m3_passage_language_drives_the_translation_display():
    for row in _items('reference_evidence'):
        assert row['passage_language'] in {'fr', 'es', 'ro', 'tr', 'en'}, row['evidence_id']
        if row['passage_language'] == 'en':  # already English: the UI shows the original only
            assert row['passage_en'] == row['passage']


def test_m3_summaries_are_flagged_and_not_treated_as_quotes():
    evidence = {e['evidence_id']: e for e in _items('reference_evidence')}
    assert all(e['passage_type'] in {'quote', 'summary'} for e in evidence.values())
    # EV-026 / EV-027 summarise a Thai-language plan in French: not direct quotes
    assert {k for k, e in evidence.items() if e['passage_type'] == 'summary'} == {'EV-026', 'EV-027'}


def test_m3_country_names_match_the_m3_reference_file():
    names = {r['country']: r['country_name'] for r in _items('references')}
    with open('data/models_input/m3/countries_reference.csv', encoding='utf-8-sig') as f:
        import csv
        expected = {r['country']: r['country_name'] for r in csv.DictReader(f)}
    assert all(expected[iso] == name for iso, name in names.items())


def test_m3_every_french_text_has_an_english_text():
    for name, pairs in (('references', REF_PAIRS), ('reference_evidence', EV_PAIRS)):
        for row in _items(name):
            for fr, en in pairs:
                if (row.get(fr) or '').strip():
                    assert (row.get(en) or '').strip(), f'{name}: {fr} filled but {en} empty'


def test_m3_reference_values_are_structured_and_match_the_evidence_text():
    """Start/end values come from the input series (first entry of `indicators`), not from text parsing."""
    refs = {r['reference_id']: r for r in _items('references')}
    r = client.get('/api/v1/m3/reference-values')
    assert r.status_code == 200, r.text
    payload = r.json()
    assert {i['reference_id'] for i in payload['items']} == set(refs)
    assert payload['tunisia'], 'Tunisia values are needed for the lever header'
    for item in payload['items']:
        ref = refs[item['reference_id']]
        assert item['indicator'] == ref['indicators'].split(';')[0]
        assert item['start_value'] is not None and item['end_value'] is not None, item['reference_id']
        text = ref['data_evidence_fr']   # consistency check only: the displayed values are the structured ones
        for value in (item['start_value'], item['end_value']):
            shown = {f'{value:.1f}'.replace('.', ','), f'{value:.2f}'.replace('.', ',')}
            assert any(s in text for s in shown), (item['reference_id'], value)
