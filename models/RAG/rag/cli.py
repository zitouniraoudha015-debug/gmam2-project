import argparse
import json
import os
import sys
from pathlib import Path

from rag.assistant import RAGAssistant
from rag.config import HybridWeights, ModelConfig, TokenBudget
from rag.corpus_paths import DOCUMENT_ROOT, runtime_directory
from rag.embeddings import (
    DEFAULT_EMBEDDING_DIMENSIONS,
    DEFAULT_EMBEDDING_MODEL,
    HashingEmbedder,
    OpenRouterEmbedder,
)
from rag.environment import load_dotenv
from rag.intent_classification import Intent, IntentAssistant
from rag.providers import OpenRouterRouter
from rag.vector_store import ChromaVectorStore, InMemoryVectorStore


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Local line-level RAG with ChromaDB")
    parser.add_argument("--root", default=str(DOCUMENT_ROOT), help="Document directory")
    parser.add_argument("--only-file", type=Path,
                        help="Index only this file within --root")
    parser.add_argument(
        "--add-file",
        type=Path,
        action="append",
        default=[],
        help="Add an external file to this root's persistent SQLite and Chroma indexes",
    )
    parser.add_argument("--rebuild", action="store_true")
    parser.add_argument("--query", help="Ask one question and exit")
    parser.add_argument("--top-k", type=int, default=8)
    parser.add_argument("--context-tokens", type=int, default=12000)
    parser.add_argument("--reserve-answer", type=int, default=1200)
    parser.add_argument("--semantic-weight", type=float, default=0.55,
                        help="TF-IDF weight inside the lexical score")
    parser.add_argument("--keyword-weight", type=float, default=0.25,
                        help="BM25 weight inside the lexical score")
    parser.add_argument("--metadata-weight", type=float, default=0.20,
                        help="Metadata weight inside the lexical score")
    parser.add_argument("--embedding-weight", type=float, default=0.35,
                        help="Share (0-1) of the final score given to vector similarity")
    parser.add_argument(
        "--models",
        default=os.getenv("RAG_CHAT_MODEL") or "openai/gpt-4o-mini",
        help="Comma-separated OpenRouter chat models, tried in order",
    )
    vectors = parser.add_argument_group("embeddings / ChromaDB")
    vectors.add_argument(
        "--vector-store", choices=["auto", "chroma", "memory", "none"], default="auto",
        help="auto = persistent local ChromaDB, memory = non-persistent",
    )
    vectors.add_argument("--collection-name", default="rag_chunk_embeddings",
                         help="ChromaDB collection to use")
    vectors.add_argument("--embedder", choices=["openrouter", "hashing"], default="openrouter",
                         help="hashing = offline, deterministic, NOT semantic (tests/demos)")
    vectors.add_argument("--embedding-model", default=DEFAULT_EMBEDDING_MODEL)
    vectors.add_argument("--embedding-dimensions", type=int, default=DEFAULT_EMBEDDING_DIMENSIONS)
    vectors.add_argument("--embedding-batch-size", type=int, default=64)
    vectors.add_argument("--skip-embedding-sync", action="store_true",
                         help="Do not embed new chunks on this run")
    vectors.add_argument("--reset-vectors", action="store_true",
                         help="Recreate the ChromaDB collection after changing model/dimensions")
    return parser.parse_args()


def build_vector_backend(args, directory: Path):
    """Return (embedder, store) or (None, None) when embeddings are off."""
    if args.embedding_weight == 0:
        return None, None
    choice = args.vector_store
    if choice == "auto":
        choice = "chroma"
    if choice == "none":
        return None, None
    if args.embedder == "hashing":
        embedder = HashingEmbedder(dimensions=args.embedding_dimensions)
    else:
        embedder = OpenRouterEmbedder(
            model=args.embedding_model,
            dimensions=args.embedding_dimensions,
            batch_size=args.embedding_batch_size,
        )
    store = (
        ChromaVectorStore(persist_directory=directory, collection_name=args.collection_name)
        if choice == "chroma" else InMemoryVectorStore()
    )
    return embedder, store


def main() -> int:
    load_dotenv()
    args = parse_args()
    if args.only_file is not None and args.add_file:
        print("--only-file cannot be combined with --add-file", file=sys.stderr)
        return 2
    decision = None
    if args.query:
        models = [
            ModelConfig(name.strip(), "OPENROUTER_API_KEY", args.context_tokens, priority)
            for priority, name in enumerate(args.models.split(","))
            if name.strip()
        ]
        if not models:
            print("No OpenRouter models configured.", file=sys.stderr)
            return 2
        router = OpenRouterRouter(models)
        intent_model = os.getenv("RAG_INTENT_MODEL")
        intent_router = (
            OpenRouterRouter([ModelConfig(intent_model, "OPENROUTER_API_KEY", args.context_tokens, 0)])
            if intent_model else router
        )
        intent_assistant = IntentAssistant(intent_router)
        try:
            decision = intent_assistant.classify(args.query)
            if decision.intent is not Intent.RAG and not (args.rebuild or args.add_file or args.reset_vectors):
                result = intent_assistant.answer(decision, args.query)
                print(json.dumps(result, ensure_ascii=False, indent=2))
                return 0
        except RuntimeError as exc:
            print(f"Intent assistant error: {exc}", file=sys.stderr)
            return 2

    weights = HybridWeights(
        semantic=args.semantic_weight,
        keyword=args.keyword_weight,
        metadata=args.metadata_weight,
        embedding=args.embedding_weight,
    )
    root = Path(args.root).resolve()
    source_file = args.only_file
    if source_file is not None and not source_file.is_absolute():
        source_file = root / source_file
    output_dir = runtime_directory(root, source_file)
    chroma_dir = output_dir if root == DOCUMENT_ROOT and source_file is None else output_dir / ".chroma"
    try:
        embedder, store = build_vector_backend(args, chroma_dir)
        assistant = RAGAssistant(
            root,
            weights=weights,
            embedder=embedder,
            vector_store=store,
            source_file=source_file,
            additional_files=[path.resolve() for path in args.add_file],
        )
    except (OSError, RuntimeError, ValueError) as exc:
        print(f"RAG setup error: {exc}", file=sys.stderr)
        return 2
    try:
        if args.rebuild:
            print(f"Indexed {assistant.index.rebuild()} chunks")
        else:
            print(f"Incrementally indexed {assistant.index.incremental_rebuild()} chunks")

        total, report = assistant.index.chunk_counts()
        print(f"SQLite chunks: {total:,} total ({total - report:,} corpus + {report:,} M2 report)")
        if store is not None:
            if isinstance(store, ChromaVectorStore):
                print(f"ChromaDB: {store.persist_directory} [{store.collection_name}]")
            try:
                store.ensure_ready(embedder.name, embedder.dimensions, reset=args.reset_vectors)
                if args.skip_embedding_sync:
                    print(f"Embedding sync skipped ({store.count()} vectors stored)")
                else:
                    interactive = sys.stdout.isatty()

                    def show(done: int, total: int) -> None:
                        if interactive:
                            print(f"  embedded {done}/{total} chunks", end="\r", flush=True)
                        elif done == total or done % (args.embedding_batch_size * 50) == 0:
                            print(f"  embedded {done}/{total} chunks", flush=True)
                    stats = assistant.sync_embeddings(args.embedding_batch_size, show)
                    stored = store.count()
                    if stored != total:
                        raise RuntimeError(f"Vector store has {stored:,} vectors for {total:,} chunks")
                    print(f"Embeddings: +{stats['added']:,} added, "
                          f"-{stats['removed']:,} removed, {stored:,} vectors stored")
            except RuntimeError as exc:
                warning = f"Embeddings unavailable; using lexical retrieval: {exc}"
                print(warning, file=sys.stderr)
                if not args.query:
                    return 2
                assistant.retriever.disable_embeddings(warning)
        else:
            print("Embeddings disabled: lexical retrieval only "
                  "(use --vector-store chroma to enable ChromaDB).")

        if not args.query:
            print("Index ready. Use --query \"...\" to ask a question.")
            return 0
        if decision.intent is Intent.RAG:
            budget = TokenBudget(args.context_tokens, args.reserve_answer)
            result = assistant.ask(decision.question, router, top_k=args.top_k, budget=budget)
            result["intent"] = decision.intent.value
        else:
            result = intent_assistant.answer(decision, args.query)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    finally:
        assistant.close()
