import argparse
import json
import os
import sys
from pathlib import Path

from rag.assistant import RAGAssistant
from rag.config import HybridWeights, ModelConfig, TokenBudget
from rag.embeddings import (
    DEFAULT_EMBEDDING_DIMENSIONS,
    DEFAULT_EMBEDDING_MODEL,
    HashingEmbedder,
    OpenRouterEmbedder,
)
from rag.environment import load_dotenv
from rag.providers import OpenRouterRouter
from rag.vector_store import ChromaVectorStore, InMemoryVectorStore

PROJECT_DIR = Path(__file__).resolve().parents[1]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Local line-level RAG with ChromaDB")
    parser.add_argument("--root", default=".", help="Document directory")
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
        default="openai/gpt-4o-mini",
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


def build_vector_backend(args):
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
            project_dir=PROJECT_DIR,
        )
    store = (
        ChromaVectorStore(collection_name=args.collection_name)
        if choice == "chroma" else InMemoryVectorStore()
    )
    return embedder, store


def main() -> int:
    args = parse_args()
    if args.only_file is not None and args.add_file:
        print("--only-file cannot be combined with --add-file", file=sys.stderr)
        return 2
    load_dotenv(PROJECT_DIR)
    weights = HybridWeights(
        semantic=args.semantic_weight,
        keyword=args.keyword_weight,
        metadata=args.metadata_weight,
        embedding=args.embedding_weight,
    )
    try:
        embedder, store = build_vector_backend(args)
    except (RuntimeError, ValueError) as exc:
        print(f"Embedding setup error: {exc}", file=sys.stderr)
        return 2
    root = Path(args.root).resolve()
    source_file = args.only_file
    if source_file is not None and not source_file.is_absolute():
        source_file = root / source_file
    additional_files = [path.resolve() for path in args.add_file]
    assistant = RAGAssistant(
        root,
        weights=weights,
        embedder=embedder,
        vector_store=store,
        source_file=source_file,
        additional_files=additional_files,
    )
    try:
        if args.rebuild:
            print(f"Indexed {assistant.index.rebuild()} chunks")
        else:
            print(f"Incrementally indexed {assistant.index.incremental_rebuild()} chunks")

        if store is not None:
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
                    print(f"Embeddings: +{stats['added']} added, "
                          f"-{stats['removed']} removed, {stats['total']} chunks total")
            except RuntimeError as exc:
                warning = f"Embeddings unavailable; using lexical retrieval: {exc}"
                print(warning, file=sys.stderr)
                assistant.retriever.disable_embeddings(warning)
        else:
            print("Embeddings disabled: lexical retrieval only "
                  "(use --vector-store chroma to enable ChromaDB).")

        if not args.query:
            print("Index ready. Use --query \"...\" to ask a question.")
            return 0
        models = [
            ModelConfig(
                name=name.strip(),
                api_key_env="OPENROUTER_API_KEY",
                context_tokens=args.context_tokens,
                priority=priority,
            )
            for priority, name in enumerate(
                args.models.split(",") if args.models else []
            )
            if name.strip()
        ]
        if not models:
            raise RuntimeError("No OpenRouter models configured")
        router = OpenRouterRouter(models, project_dir=PROJECT_DIR)
        budget = TokenBudget(args.context_tokens, args.reserve_answer)
        result = assistant.ask(args.query, router, top_k=args.top_k, budget=budget)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    finally:
        assistant.close()
