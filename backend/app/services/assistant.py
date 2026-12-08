"""Bridge between POST /api/v1/assistant/chat and the TEIP RAG system (models/RAG).

Flow per question (same as models/RAG/rag/interface.py, without Streamlit):
  1. IntentAssistant classifies the message (greeting / general knowledge / off-topic / TEIP evidence).
  2. Non-evidence intents get a direct answer: no search, no citations.
  3. Evidence questions go to RAGAssistant.ask() over the prebuilt index in data/models_output/rag.
The returned dicts are passed to the frontend unchanged (see frontend/src/lib/assistantTypes.ts).
"""
from __future__ import annotations

import os
import sys
import threading
from pathlib import Path

RAG_PACKAGE_DIR = Path(__file__).resolve().parents[3] / 'models' / 'RAG'
if str(RAG_PACKAGE_DIR) not in sys.path:
    # The RAG code imports itself as the top-level package `rag`.
    sys.path.insert(0, str(RAG_PACKAGE_DIR))

from rag.assistant import RAGAssistant  # noqa: E402
from rag.config import ModelConfig  # noqa: E402
from rag.corpus_paths import DOCUMENT_ROOT, RAG_OUTPUT  # noqa: E402
from rag.environment import load_dotenv  # noqa: E402
from rag.intent_classification import Intent, IntentAssistant, IntentClassificationError  # noqa: E402
from rag.providers import OpenRouterRouter  # noqa: E402

API_KEY_ENV = 'OPENROUTER_API_KEY'
DEFAULT_CHAT_MODEL = 'openai/gpt-4o-mini'
CONTEXT_TOKENS = 12000
TOP_K = 8
MODEL_TIMEOUT = 25  # seconds per model before falling back to the next one
INDEX_FILE = RAG_OUTPUT / '.rag_index.sqlite'
CHROMA_FILE = RAG_OUTPUT / 'chroma.sqlite3'
BUILD_COMMAND = r'cd models\RAG; ..\..\.venv\Scripts\python.exe -m rag --root ..\..\data\models_input --rebuild'

# One question at a time: the SQLite index registers its sources on open.
_lock = threading.Lock()


class AssistantUnavailable(RuntimeError):
    """The assistant is not set up (missing key or index). Maps to HTTP 503."""


class AssistantFailed(RuntimeError):
    """The model provider failed for this question. Maps to HTTP 502."""


# Models written as "google:<model>" call Google AI Studio's OpenAI-compatible endpoint with GEMINI_API_KEY.
GOOGLE_PREFIX = 'google:'
GOOGLE_KEY_ENV = 'GEMINI_API_KEY'
GOOGLE_API_URL = 'https://generativelanguage.googleapis.com/v1beta/openai/chat/completions'


def _model_config(name: str, priority: int) -> ModelConfig:
    if name.startswith(GOOGLE_PREFIX):
        return ModelConfig(name[len(GOOGLE_PREFIX):], GOOGLE_KEY_ENV, CONTEXT_TOKENS, priority, GOOGLE_API_URL)
    return ModelConfig(name, API_KEY_ENV, CONTEXT_TOKENS, priority)


def _model_list(value: str | None) -> list[ModelConfig]:
    """Comma-separated models, tried in order: OpenRouter slugs, or google:<model> for Google AI Studio."""
    names = [name.strip() for name in (value or '').split(',') if name.strip()]
    return [_model_config(name, priority) for priority, name in enumerate(names)]


def _models() -> tuple[list[ModelConfig], list[ModelConfig]]:
    chat = _model_list(os.getenv('RAG_CHAT_MODEL')) or _model_list(DEFAULT_CHAT_MODEL)
    intent = _model_list(os.getenv('RAG_INTENT_MODEL')) or chat
    return chat, intent


def _vector_backend():
    """Embedder + Chroma store when vectors were synced; otherwise lexical retrieval only."""
    if not CHROMA_FILE.is_file():
        return None, None
    from rag.embeddings import OpenRouterEmbedder
    from rag.vector_store import ChromaVectorStore
    embedder, store = OpenRouterEmbedder(), ChromaVectorStore()
    try:
        store.ensure_ready(embedder.name, embedder.dimensions)
        if store.count():
            return embedder, store
    except Exception:  # noqa: BLE001 - vector search is optional; fall back to lexical retrieval
        pass
    store.close()
    return None, None


def _answer_with_evidence(question: str, chat_models: list[ModelConfig]) -> dict:
    if not INDEX_FILE.is_file():
        raise AssistantUnavailable(f'The RAG index has not been built yet. Build it once with: {BUILD_COMMAND}')
    embedder, store = _vector_backend()
    assistant = None
    try:
        assistant = RAGAssistant(DOCUMENT_ROOT, embedder=embedder, vector_store=store)
        assistant.index.db.commit()  # release the source-registration transaction before remote calls
        answer = assistant.ask(question, OpenRouterRouter(chat_models, timeout=MODEL_TIMEOUT), top_k=TOP_K)
    except FileNotFoundError as exc:
        raise AssistantUnavailable(str(exc)) from exc
    finally:
        if assistant is not None:
            assistant.close()
        elif store is not None:
            store.close()
    answer['intent'] = Intent.RAG.value
    return answer


def answer(question: str) -> dict:
    """Answer one chat message. Raises AssistantUnavailable or AssistantFailed."""
    load_dotenv()
    chat_models, intent_models = _models()
    missing = sorted({m.api_key_env for m in chat_models + intent_models if not os.getenv(m.api_key_env)})
    if len(missing) == len({m.api_key_env for m in chat_models + intent_models}):
        raise AssistantUnavailable(f'{" and ".join(missing)} is not set. Add it to the .env file in the project root '
                                   'and restart the backend.')
    with _lock:
        try:
            intents = IntentAssistant(OpenRouterRouter(intent_models, timeout=MODEL_TIMEOUT))
            decision = intents.classify(question)
            if decision.intent is not Intent.RAG:
                return intents.answer(decision, question)
            return _answer_with_evidence(decision.question, chat_models)
        except (AssistantUnavailable, AssistantFailed):
            raise
        except IntentClassificationError as exc:
            raise AssistantFailed(str(exc)) from exc
        except RuntimeError as exc:  # OpenRouter errors (auth, quota, network) surface as RuntimeError
            raise AssistantFailed(f'The language model could not answer: {exc}') from exc
