from dataclasses import dataclass


@dataclass(frozen=True)
class ModelConfig:
    name: str
    api_key_env: str
    context_tokens: int
    priority: int


@dataclass(frozen=True)
class TokenBudget:
    context_tokens: int
    reserve_for_answer: int = 1200

    def content_limit(self) -> int:
        return max(256, self.context_tokens - self.reserve_for_answer)


@dataclass(frozen=True)
class HybridWeights:
    semantic: float = 0.55
    keyword: float = 0.25
    metadata: float = 0.20

    def __post_init__(self) -> None:
        total = self.semantic + self.keyword + self.metadata
        if total <= 0:
            raise ValueError("Hybrid weights must have a positive sum")
        object.__setattr__(self, "semantic", self.semantic / total)
        object.__setattr__(self, "keyword", self.keyword / total)
        object.__setattr__(self, "metadata", self.metadata / total)
