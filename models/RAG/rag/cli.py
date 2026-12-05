import argparse
import json
from pathlib import Path

from rag.assistant import RAGAssistant
from rag.config import HybridWeights, ModelConfig, TokenBudget
from rag.providers import OpenRouterRouter

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Local line-level RAG")
    parser.add_argument("--root", default=".", help="Document directory")
    parser.add_argument("--rebuild", action="store_true")
    parser.add_argument("--query", help="Ask one question and exit")
    parser.add_argument("--top-k", type=int, default=8)
    parser.add_argument("--context-tokens", type=int, default=12000)
    parser.add_argument("--reserve-answer", type=int, default=1200)
    parser.add_argument("--semantic-weight", type=float, default=0.55)
    parser.add_argument("--keyword-weight", type=float, default=0.25)
    parser.add_argument("--metadata-weight", type=float, default=0.20)
    parser.add_argument(
        "--models",
        default="openai/gpt-4o-mini",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    weights = HybridWeights(
        semantic=args.semantic_weight,
        keyword=args.keyword_weight,
        metadata=args.metadata_weight,
    )
    assistant = RAGAssistant(Path(args.root).resolve(), weights=weights)
    try:
        if args.rebuild:
            print(f"Indexed {assistant.index.rebuild()} chunks")
        else:
            print(f"Incrementally indexed {assistant.index.incremental_rebuild()} chunks")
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
            raise RuntimeError("No Groq models configured")
        router = OpenRouterRouter(models, project_dir=Path(__file__).resolve().parents[1])
        budget = TokenBudget(args.context_tokens, args.reserve_answer)
        result = assistant.ask(args.query, router, top_k=args.top_k, budget=budget)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    finally:
        assistant.close()
