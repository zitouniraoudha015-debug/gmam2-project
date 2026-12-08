"""Bridge the FastAPI assistant route to the existing RAG package."""
import asyncio
import json
import logging
import os
import sqlite3
import sys
from pathlib import Path
from threading import Event
from typing import AsyncIterator, Callable

# The standalone RAG package also runs as `python -m rag` from models/RAG.
_RAG_PACKAGE_PARENT = Path(__file__).resolve().parents[3] / "models" / "RAG"
if str(_RAG_PACKAGE_PARENT) not in sys.path:
    sys.path.insert(0, str(_RAG_PACKAGE_PARENT))

from rag.assistant import RAGAssistant
from rag.config import ModelConfig
from rag.corpus_paths import DOCUMENT_ROOT, RAG_OUTPUT
from rag.embeddings import HashingEmbedder, OpenRouterEmbedder
from rag.environment import load_dotenv
from rag.intent_classification import Intent, IntentAssistant
from rag.providers import OpenRouterRouter
from rag.vector_store import ChromaVectorStore


logger = logging.getLogger(__name__)


class AssistantUnavailable(RuntimeError):
    """A failure the UI can report without exposing credentials or local paths."""


class _StreamingRouter(OpenRouterRouter):
    def __init__(self, models, on_delta: Callable[[str], None]):
        super().__init__(models)
        self._on_delta = on_delta

    def complete(self, messages: list[dict], temperature: float = 0.2, *, on_delta=None) -> dict:
        return super().complete(messages, temperature, on_delta=on_delta or self._on_delta)


def _router(model_name: str, on_delta: Callable[[str], None] | None = None) -> OpenRouterRouter:
    models = [ModelConfig(model_name, "OPENROUTER_API_KEY", 12000, 0)]
    return OpenRouterRouter(models) if on_delta is None else _StreamingRouter(models, on_delta)


def _query_index(question: str, router: OpenRouterRouter) -> dict:
    if not all((RAG_OUTPUT / name).is_file() for name in (".rag_index.sqlite", "chroma.sqlite3")):
        raise AssistantUnavailable("The RAG index is missing. Build it from models/RAG before asking data questions.")

    store = ChromaVectorStore(persist_directory=RAG_OUTPUT)
    assistant = None
    try:
        model, dimensions = store.open_existing()
        if store.count() == 0:
            raise AssistantUnavailable("The Chroma collection is empty. Sync its embeddings before asking data questions.")
        embedder = (
            HashingEmbedder(dimensions)
            if model == HashingEmbedder.name
            else OpenRouterEmbedder(model=model, dimensions=dimensions)
        )
        assistant = RAGAssistant(
            DOCUMENT_ROOT, embedder=embedder, vector_store=store, read_only_index=True,
        )
        if not assistant.index.db.execute("SELECT 1 FROM chunks LIMIT 1").fetchone():
            raise AssistantUnavailable("The RAG chunk index is empty.")
        result = assistant.ask(question, router, top_k=8)
    finally:
        if assistant is None:
            store.close()
        else:
            assistant.close()

    result["intent"] = Intent.RAG.value
    # React renders structured references, so omit the CLI footer with local paths.
    if result.get("references"):
        result["answer"] = result["answer"].rsplit("\n\nReferences:\n", 1)[0]
    for item in (*result.get("sources", []), *result.get("references", [])):
        item["source"] = item["file_path"]
    if "checkpoint" in result:
        result["checkpoint"] = Path(result["checkpoint"]).name
    if result["retrieval"].get("warning"):
        result["retrieval"]["warning"] = "Semantic search was unavailable."
    return result


def answer_question(
    question: str,
    history: list[dict],
    on_delta: Callable[[str], None] | None = None,
) -> dict:
    load_dotenv()
    if not os.getenv("OPENROUTER_API_KEY"):
        raise AssistantUnavailable("Configure OPENROUTER_API_KEY before using the assistant.")

    chat_model = os.getenv("RAG_CHAT_MODEL") or "openai/gpt-4o-mini"
    intent_model = os.getenv("RAG_INTENT_MODEL") or chat_model
    intent_assistant = IntentAssistant(_router(intent_model))
    try:
        decision = intent_assistant.classify(question, history)
        if decision.intent is not Intent.RAG:
            return intent_assistant.answer(decision, question, on_delta)
    except (OSError, RuntimeError, ValueError) as exc:
        logger.warning("Assistant routing or direct answer failed: %s", type(exc).__name__)
        if "HTTP 402" in str(exc):
            raise AssistantUnavailable("OpenRouter rejected the request with HTTP 402. Check the active key's credits and spending limit.") from exc
        raise AssistantUnavailable("The assistant model is unavailable. Check the OpenRouter configuration.") from exc

    try:
        return _query_index(decision.question, _router(chat_model, on_delta))
    except AssistantUnavailable:
        raise
    except (OSError, RuntimeError, ValueError, sqlite3.Error) as exc:
        logger.warning("Assistant evidence query failed: %s", type(exc).__name__)
        raise AssistantUnavailable("The RAG index or answer model is unavailable. Check the backend configuration.") from exc


class _StreamClosed(Exception):
    """The browser stopped reading the response."""


async def stream_answer(question: str, history: list[dict]) -> AsyncIterator[str]:
    """Forward model deltas, then send the structured answer with citations."""
    loop = asyncio.get_running_loop()
    events: asyncio.Queue[dict] = asyncio.Queue()
    stopped = Event()

    def emit(event: dict) -> None:
        if not stopped.is_set() and not loop.is_closed():
            loop.call_soon_threadsafe(events.put_nowait, event)

    def on_delta(text: str) -> None:
        if stopped.is_set():
            raise _StreamClosed
        emit({"type": "delta", "text": text})

    def worker() -> None:
        try:
            result = answer_question(question, history, on_delta)
            emit({"type": "done", "response": result})
        except _StreamClosed:
            return
        except AssistantUnavailable as exc:
            emit({"type": "error", "message": str(exc)})
        except Exception:
            logger.exception("Assistant response stream failed")
            emit({"type": "error", "message": "The assistant could not complete the response."})

    task = asyncio.create_task(asyncio.to_thread(worker))
    try:
        while True:
            event = await events.get()
            yield json.dumps(event, ensure_ascii=False) + "\n"
            if event["type"] != "delta":
                return
    finally:
        stopped.set()
        task.cancel()
