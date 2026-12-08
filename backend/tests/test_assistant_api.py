"""POST /api/v1/assistant/chat wiring to the RAG system. No network: the model and index are faked."""
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.services import assistant
from rag.intent_classification import Intent, IntentClassificationError, IntentDecision

client = TestClient(app)
URL = '/api/v1/assistant/chat'


class FakeIntents:
    intent = Intent.GENERAL_CONVERSATION
    error: Exception | None = None

    def __init__(self, router):
        pass

    def classify(self, query, history=()):
        if FakeIntents.error:
            raise FakeIntents.error
        return IntentDecision(FakeIntents.intent, 'standalone: ' + query, 'en')

    def answer(self, decision, original_query, on_delta=None):
        return {'answer': 'Hello!', 'intent': decision.intent.value, 'model': 'fake', 'sources': [],
                'references': [], 'retrieval': {'skipped': True, 'embeddings_used': False}}


class FakeRAG:
    asked: list[str] = []

    def __init__(self, root, embedder=None, vector_store=None):
        self.index = type('I', (), {'db': type('D', (), {'commit': lambda self: None})()})()

    def ask(self, query, router, top_k=8):
        FakeRAG.asked.append(query)
        return {'answer': 'Demand was 1 GWh [C1].', 'sources': [], 'references': [], 'categories': [],
                'model': 'fake', 'retrieval': {'embeddings_used': False}, 'missing_years': [],
                'closest_available_years': {2030: None}}

    def close(self):
        pass


@pytest.fixture
def fake_rag(monkeypatch, tmp_path):
    monkeypatch.setenv('OPENROUTER_API_KEY', 'test-key')
    monkeypatch.setattr(assistant, 'load_dotenv', lambda: None)
    monkeypatch.setattr(assistant, 'IntentAssistant', FakeIntents)
    monkeypatch.setattr(assistant, 'RAGAssistant', FakeRAG)
    index = tmp_path / '.rag_index.sqlite'
    index.write_text('')
    monkeypatch.setattr(assistant, 'INDEX_FILE', index)
    monkeypatch.setattr(assistant, 'CHROMA_FILE', tmp_path / 'missing-chroma.sqlite3')
    FakeIntents.intent, FakeIntents.error, FakeRAG.asked = Intent.GENERAL_CONVERSATION, None, []
    return index


def test_google_prefix_uses_ai_studio_endpoint_and_key(monkeypatch):
    monkeypatch.setenv('RAG_CHAT_MODEL', 'google:gemini-x-flash, openai/gpt-4o-mini')
    monkeypatch.delenv('RAG_INTENT_MODEL', raising=False)
    chat, intent = assistant._models()
    assert [(m.name, m.api_key_env, m.priority) for m in chat] == [
        ('gemini-x-flash', 'GEMINI_API_KEY', 0), ('openai/gpt-4o-mini', 'OPENROUTER_API_KEY', 1)]
    assert chat[0].api_url == assistant.GOOGLE_API_URL and chat[1].api_url is None
    assert intent == chat


def test_missing_api_key_is_503_with_setup_hint(monkeypatch):
    monkeypatch.delenv('RAG_CHAT_MODEL', raising=False)
    monkeypatch.delenv('RAG_INTENT_MODEL', raising=False)
    monkeypatch.delenv('OPENROUTER_API_KEY', raising=False)
    monkeypatch.setattr(assistant, 'load_dotenv', lambda: None)
    r = client.post(URL, json={'question': 'hi'})
    assert r.status_code == 503
    assert 'OPENROUTER_API_KEY' in r.json()['detail']


def test_direct_answer_is_returned_unchanged(fake_rag):
    r = client.post(URL, json={'question': 'hello'})
    assert r.status_code == 200
    body = r.json()
    assert body['answer'] == 'Hello!' and body['sources'] == [] and body['references'] == []
    assert FakeRAG.asked == []


def test_evidence_question_uses_rag_with_standalone_question(fake_rag):
    FakeIntents.intent = Intent.RAG
    r = client.post(URL, json={'question': 'demand 2022?'})
    assert r.status_code == 200
    body = r.json()
    assert body['intent'] == 'rag' and body['answer'].startswith('Demand')
    assert body['closest_available_years'] == {'2030': None}
    assert FakeRAG.asked == ['standalone: demand 2022?']


def test_missing_index_is_503_with_build_command(fake_rag, monkeypatch, tmp_path):
    FakeIntents.intent = Intent.RAG
    monkeypatch.setattr(assistant, 'INDEX_FILE', tmp_path / 'absent.sqlite')
    r = client.post(URL, json={'question': 'demand 2022?'})
    assert r.status_code == 503
    assert 'python.exe -m rag' in r.json()['detail']


@pytest.mark.parametrize('error', [IntentClassificationError('Could not classify'), RuntimeError('401 bad key')])
def test_provider_failures_are_502(fake_rag, error):
    FakeIntents.error = error
    r = client.post(URL, json={'question': 'hello'})
    assert r.status_code == 502


def test_unknown_run_id_still_404(fake_rag):
    assert client.post(URL, json={'question': 'hi', 'run_id': 'nope'}).status_code == 404
