"""Local TEIP RAG chat. From models/RAG, run: python -m streamlit run rag/interface.py."""
from __future__ import annotations

import os
import re
from pathlib import Path
from time import monotonic

import streamlit as st

from rag.assistant import RAGAssistant
from rag.config import ModelConfig
from rag.corpus_paths import DOCUMENT_ROOT, EPISODE_REPORT, RAG_OUTPUT, document_paths
from rag.embeddings import OpenRouterEmbedder
from rag.environment import load_dotenv
from rag.intent_classification import Intent, IntentAssistant
from rag.providers import OpenRouterRouter
from rag.vector_store import ChromaVectorStore


CITATION_PATTERN = re.compile(r"\[C(\d+)\](?!\()")
CHAT_MODEL = "openai/gpt-4o-mini"


class StreamingRouter(OpenRouterRouter):
    """Stream through the callback while keeping the response shape RAGAssistant expects."""

    def __init__(self, models, on_delta):
        super().__init__(models)
        self.on_delta = on_delta

    def complete(self, messages: list[dict], temperature: float = 0.2) -> dict:
        return super().complete(messages, temperature, on_delta=self.on_delta)


def markdown_answer(text: str, turn: int, references: list[dict]) -> str:
    numbers = {source["number"] for source in references}

    def link(match: re.Match) -> str:
        number = int(match.group(1))
        return f"[C{number}](#turn-{turn}-source-{number})" if number in numbers else match.group(0)

    return CITATION_PATTERN.sub(link, text)


def source_download(source: str | None, allowed: set[Path]) -> Path | None:
    if not source:
        return None
    path = Path(source)
    if not path.is_absolute():
        return None
    resolved = path.resolve()
    return resolved if resolved in allowed and resolved.is_file() else None


def render_answer(message: dict, turn: int) -> None:
    references = message.get("references", [])
    if message["text"]:
        st.markdown(markdown_answer(message["text"], turn, references))
    if message.get("error"):
        st.error(message["error"])
    if message.get("warning"):
        st.caption(message["warning"])
    if not references:
        return

    allowed = {
        path.resolve() for path in document_paths(DOCUMENT_ROOT)
        if path.is_file() and not any(part.startswith(".") for part in path.relative_to(DOCUMENT_ROOT).parts)
    }
    allowed.add(EPISODE_REPORT.resolve())
    st.markdown("#### Sources")
    sources = {chunk["chunk_id"]: chunk for chunk in message.get("sources", [])}
    shown_files = set()
    for source in references:
        number = source["number"]
        st.markdown(f'<span id="turn-{turn}-source-{number}"></span>', unsafe_allow_html=True)
        line = source["line_start"]
        end = source["line_end"]
        location = f"line {line}" if end == line else f"lines {line}–{end}"
        years = ", ".join(map(str, source["reporting_years"]))
        label = f"C{number} · {source['file_path']} · {location}"
        if years:
            label += f" · {years}"
        with st.expander(label):
            excerpt = sources.get(source["chunk_id"], {}).get("text", "")
            if excerpt:
                st.code(excerpt.partition("\n")[2] or excerpt, language="text")
            path = source_download(source.get("source"), allowed)
            if path and path not in shown_files:
                st.download_button(
                    f"Download {path.name}", data=path.read_bytes(), file_name=path.name,
                    key=f"turn-{turn}-download-{number}", on_click="ignore",
                )
                shown_files.add(path)


def run_turn(query: str, history: list[dict], on_delta) -> dict:
    models = [ModelConfig(
        name=os.getenv("RAG_CHAT_MODEL") or CHAT_MODEL, api_key_env="OPENROUTER_API_KEY",
        context_tokens=12000, priority=0,
    )]
    intent_model = os.getenv("RAG_INTENT_MODEL")
    intent_models = (
        [ModelConfig(intent_model, "OPENROUTER_API_KEY", 12000, 0)] if intent_model else models
    )
    intent_assistant = IntentAssistant(OpenRouterRouter(intent_models))
    decision = intent_assistant.classify(query, history)
    if decision.intent is not Intent.RAG:
        answer = intent_assistant.answer(decision, query, on_delta)
        return {"role": "assistant", "text": answer["answer"], "intent": answer["intent"]}

    if not (RAG_OUTPUT / "chroma.sqlite3").is_file() or not (RAG_OUTPUT / ".rag_index.sqlite").is_file():
        raise RuntimeError("The RAG index is missing. From models/RAG, run `python -m rag --vector-store chroma`.")

    embedder = OpenRouterEmbedder()
    store = ChromaVectorStore()
    assistant = None
    try:
        store.ensure_ready(embedder.name, embedder.dimensions)
        if not store.count():
            raise RuntimeError("The Chroma collection is empty. Run the RAG embedding command first.")
        assistant = RAGAssistant(DOCUMENT_ROOT, embedder=embedder, vector_store=store)
        # Release the index's source-registration transaction before remote requests.
        assistant.index.db.commit()
        answer = assistant.ask(decision.question, StreamingRouter(models, on_delta), top_k=8)
    finally:
        if assistant is None:
            store.close()
        else:
            assistant.close()

    retrieval_warning = answer["retrieval"].get("warning")
    text = answer["answer"]
    if answer.get("references"):
        text = text.rsplit("\n\nReferences:\n", 1)[0]
    return {
        "role": "assistant", "text": text, "intent": decision.intent.value,
        "references": answer.get("references", []), "sources": answer.get("sources", []),
        "warning": retrieval_warning,
        "error": None if answer.get("model") else "Answer generation is unavailable. Try again in a new turn.",
    }


def main() -> None:
    st.set_page_config(page_title="TEIP Energy Assistant", page_icon="⚡", layout="centered")
    st.markdown(
        """<style>
        .block-container { max-width: 58rem; padding-top: 2.5rem; padding-bottom: 6rem; }
        [data-testid="stChatMessage"] { margin-top: .65rem; border-radius: 1rem; }
        </style>""",
        unsafe_allow_html=True,
    )
    load_dotenv()
    if "teip_messages" not in st.session_state:
        st.session_state.teip_messages = []
    messages = st.session_state.teip_messages

    with st.sidebar:
        st.subheader("Conversation")
        if st.button("New conversation", type="secondary"):
            st.session_state.teip_messages = []
            st.rerun()
        st.caption("History stays in this browser session.")
        st.divider()
        st.subheader("Sources")
        st.caption("Tunisia energy datasets and the M2 diagnostic report.")

    st.title("TEIP Energy Assistant")
    st.caption("Ask about Tunisia’s energy data or investigate an M2 anomaly.")
    if not os.getenv("OPENROUTER_API_KEY"):
        st.error("Set OPENROUTER_API_KEY in the TEIP .env file to use the chat.")
        return

    for turn, message in enumerate(messages):
        with st.chat_message(message["role"]):
            if message["role"] == "assistant":
                render_answer(message, turn)
            else:
                st.markdown(message["text"])

    if not messages:
        st.markdown("**Try asking**")
        st.markdown("- How much electricity did Tunisia generate in 2022?\n"
                    "- What factors does the M2 report identify for confirmed production anomalies?")

    query = st.chat_input("Ask about Tunisia’s energy data…", max_chars=3000)
    if not query or not query.strip():
        return
    query = query.strip()
    history = messages.copy()
    messages.append({"role": "user", "text": query})
    with st.chat_message("user"):
        st.markdown(query)
    with st.chat_message("assistant"):
        response = st.empty()
        response.caption("Reading your question…")
        partial = []
        last_render = 0.0

        def on_delta(delta: str) -> None:
            nonlocal last_render
            partial.append(delta)
            now = monotonic()
            if now - last_render >= 0.05:
                response.markdown("".join(partial) + " ▍")
                last_render = now

        try:
            message = run_turn(query, history, on_delta)
        except (RuntimeError, ValueError, OSError) as exc:
            message = {
                "role": "assistant", "text": "".join(partial),
                "error": (f"The answer stopped before completion. {exc}" if partial else str(exc)),
            }
        response.empty()
        render_answer(message, len(messages))
    messages.append(message)


if __name__ == "__main__":
    main()
