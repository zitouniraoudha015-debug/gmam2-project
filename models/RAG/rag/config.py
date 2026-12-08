from dataclasses import dataclass


@dataclass(frozen=True)
class ModelConfig:
    name: str
    api_key_env: str
    context_tokens: int
    priority: int
    # OpenAI-compatible chat-completions URL; None means OpenRouter.
    api_url: str | None = None


@dataclass(frozen=True)
class TokenBudget:
    context_tokens: int
    reserve_for_answer: int = 1200

    def content_limit(self) -> int:
        return max(256, self.context_tokens - self.reserve_for_answer)


@dataclass(frozen=True)
class HybridWeights:
    """Scoring weights.

    ``semantic`` (TF-IDF), ``keyword`` (BM25) and ``metadata`` are normalized
    among themselves and form the lexical score. ``embedding`` is the share of
    the final score given to the ChromaDB vector similarity:

        final = (1 - embedding) * lexical + embedding * embedding_score

    When embeddings are unavailable the share is 0 and the lexical score is
    used alone, exactly as before embeddings were added.
    """
    semantic: float = 0.55
    keyword: float = 0.25
    metadata: float = 0.20
    embedding: float = 0.35

    def __post_init__(self) -> None:
        total = self.semantic + self.keyword + self.metadata
        if total <= 0:
            raise ValueError("Hybrid weights must have a positive sum")
        if not 0.0 <= self.embedding <= 1.0:
            raise ValueError("Embedding weight must be between 0 and 1")
        object.__setattr__(self, "semantic", self.semantic / total)
        object.__setattr__(self, "keyword", self.keyword / total)
        object.__setattr__(self, "metadata", self.metadata / total)


@dataclass(frozen=True)
class EmbeddingConfig:
    model: str = "openai/text-embedding-3-small"
    dimensions: int = 1536
    batch_size: int = 64
