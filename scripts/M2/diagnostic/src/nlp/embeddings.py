"""
Local multilingual embedding model loader.

Purpose: single shared entry point for encoding text into vectors, used by
news_intelligence/deduplication, future classification, and the future
rag/ module. Runs entirely locally (no external embedding API) per project
decision (see .env.example / IMPLEMENTATION_STATUS.md): default model is
Qwen/Qwen3-Embedding-0.6B, chosen as the project default for EN/FR/AR
multilingual retrieval without a formal benchmark run yet (see
`known limitations` below).

Configuration (env vars, see .env.example):
  TEI_EMBEDDING_PROVIDER - only "local" is supported (default).
  TEI_EMBEDDING_MODEL    - HuggingFace model id (default
                           "Qwen/Qwen3-Embedding-0.6B").
  TEI_EMBEDDING_DEVICE   - "cuda", "cpu", or "auto" (default "cuda", with
                           automatic fallback to CPU if CUDA is unavailable
                           so the pipeline never hard-fails on machines
                           without a GPU).

Status: IMPLEMENTED for model loading + encoding + cosine similarity.
Requires the optional `sentence-transformers` + `torch` dependencies
(see requirements.txt) — raises a clear ImportError with install
instructions if they are missing, rather than failing obscurely.

Known limitation: BGE-M3 and multilingual-E5 benchmarking against Qwen3-
Embedding-0.6B (as required by the spec's evaluation section) has NOT been
performed yet. Qwen3-Embedding-0.6B is used as the current project default
by explicit user decision, not because a benchmark proved it superior.
"""
from __future__ import annotations

import os
import threading
from dataclasses import dataclass
from typing import Any

DEFAULT_MODEL = "Qwen/Qwen3-Embedding-0.6B"

_model_lock = threading.Lock()
_model_cache: dict[str, Any] = {}


class EmbeddingBackendUnavailable(Exception):
    """Raised when the optional embedding dependencies are not installed."""


def _resolve_device(requested: str | None) -> str:
    requested = (requested or os.environ.get("TEI_EMBEDDING_DEVICE", "cuda")).lower()
    if requested == "cpu":
        return "cpu"
    try:
        import torch
    except ImportError:
        return "cpu"
    if requested in ("cuda", "auto") and torch.cuda.is_available():
        return "cuda"
    return "cpu"


@dataclass
class EmbeddingResult:
    texts: list[str]
    vectors: Any  # numpy.ndarray, shape (n_texts, dim) — typed Any to avoid a hard numpy import at module load
    model_name: str
    device: str


def _load_model(model_name: str, device: str):
    cache_key = f"{model_name}::{device}"
    with _model_lock:
        if cache_key in _model_cache:
            return _model_cache[cache_key]
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise EmbeddingBackendUnavailable(
                "sentence-transformers is not installed. Install it with: "
                "pip install sentence-transformers torch "
                "(see TEI/requirements.txt optional dependencies)."
            ) from exc
        model = SentenceTransformer(model_name, device=device)
        _model_cache[cache_key] = model
        return model


def encode_texts(
    texts: list[str],
    model_name: str | None = None,
    device: str | None = None,
    batch_size: int = 16,
    normalize: bool = True,
) -> EmbeddingResult:
    """Encode a list of texts into dense vectors using the configured local
    embedding model. Supports English, French and Arabic text (Qwen3-
    Embedding is a multilingual model).

    Caches the loaded model in-process across calls (keyed by model name +
    device) to avoid re-loading weights for every batch — important given
    the resource constraints documented for this project (RTX 2050, 4GB
    VRAM, 16GB RAM).

    Raises EmbeddingBackendUnavailable if sentence-transformers/torch are
    not installed. Never returns fabricated vectors.
    """
    resolved_model_name = model_name or os.environ.get("TEI_EMBEDDING_MODEL", DEFAULT_MODEL)
    resolved_device = _resolve_device(device)

    model = _load_model(resolved_model_name, resolved_device)
    vectors = model.encode(
        texts,
        batch_size=batch_size,
        normalize_embeddings=normalize,
        convert_to_numpy=True,
        show_progress_bar=False,
    )
    return EmbeddingResult(
        texts=texts,
        vectors=vectors,
        model_name=resolved_model_name,
        device=resolved_device,
    )


def cosine_similarity_matrix(vectors) -> Any:
    """Compute the pairwise cosine similarity matrix for a set of (ideally
    already L2-normalized) vectors. Returns a numpy array of shape
    (n, n). Works regardless of whether vectors are normalized."""
    import numpy as np

    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    norms[norms == 0] = 1.0  # avoid division by zero for zero-vectors
    normalized = vectors / norms
    return normalized @ normalized.T
