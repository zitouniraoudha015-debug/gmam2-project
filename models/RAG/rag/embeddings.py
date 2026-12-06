"""Embedding providers.

``OpenRouterEmbedder`` calls the OpenRouter ``/embeddings`` endpoint with the
same ``OPENROUTER_API_KEY`` already used for answer generation.
``HashingEmbedder`` is a deterministic, offline stand-in (feature hashing). It
is NOT semantic: use it only for tests, demos and development without network.
"""
import json
import math
import os
import time
import urllib.error
import urllib.request
import zlib
from pathlib import Path
from typing import Optional, Protocol

from rag.chunk import tokenize
from rag.environment import load_dotenv

DEFAULT_EMBEDDING_MODEL = "openai/text-embedding-3-small"
DEFAULT_EMBEDDING_DIMENSIONS = 1536
MAX_EMBEDDING_CHARS = 6000


class Embedder(Protocol):
    name: str
    dimensions: int

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Return one vector of ``dimensions`` floats per input text."""
        ...


def chunk_embedding_text(raw: str, category: str = "") -> str:
    """Build the text that is embedded for a stored chunk.

    Stored chunks look like ``<path>:<line>\\n<line text>``. The path/line
    header is dropped (it is noise for meaning); the file name is kept as a
    short topic prefix. Tabular ``key=value | key=value`` rows are rewritten as
    ``key: value; key: value`` so the keys read like natural language.
    """
    header, _, body = raw.partition("\n")
    if not body:
        body, header = header, ""
    stem = ""
    if header:
        stem = Path(header.rsplit(":", 1)[0]).stem.replace("_", " ").replace("-", " ")
    if category == "data":
        body = body.replace(" | ", "; ").replace("=", ": ")
    text = f"{stem}: {body}" if stem else body
    text = text.strip() or " "
    return text[:MAX_EMBEDDING_CHARS]


class HashingEmbedder:
    """Deterministic bag-of-words hashing embedder (offline, not semantic)."""

    name = "hashing"

    def __init__(self, dimensions: int = 256):
        if dimensions < 8:
            raise ValueError("dimensions must be at least 8")
        self.dimensions = dimensions

    def _embed_one(self, text: str) -> list[float]:
        vector = [0.0] * self.dimensions
        tokens = tokenize(text)
        features = tokens + [f"{a}_{b}" for a, b in zip(tokens, tokens[1:])]
        for feature in features:
            hashed = zlib.crc32(feature.encode("utf-8"))
            sign = 1.0 if (hashed >> 31) & 1 else -1.0
            vector[hashed % self.dimensions] += sign
        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector
        return [value / norm for value in vector]

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [self._embed_one(text) for text in texts]


class OpenRouterEmbedder:
    API_URL = "https://openrouter.ai/api/v1/embeddings"

    def __init__(
        self,
        model: str = DEFAULT_EMBEDDING_MODEL,
        dimensions: int = DEFAULT_EMBEDDING_DIMENSIONS,
        api_key_env: str = "OPENROUTER_API_KEY",
        batch_size: int = 64,
        timeout: int = 60,
        max_retries: int = 4,
        send_dimensions: bool = True,
        project_dir: Optional[Path] = None,
    ):
        self.name = model
        self.dimensions = dimensions
        self.api_key_env = api_key_env
        self.batch_size = max(1, batch_size)
        self.timeout = timeout
        self.max_retries = max(1, max_retries)
        self.send_dimensions = send_dimensions
        load_dotenv(project_dir or Path(__file__).resolve().parents[1])

    def _request(self, batch: list[str]) -> list[list[float]]:
        api_key = os.getenv(self.api_key_env)
        if not api_key:
            raise RuntimeError(f"Missing {self.api_key_env} (set it in .env)")
        body = {"model": self.name, "input": batch}
        if self.send_dimensions:
            body["dimensions"] = self.dimensions
        request = urllib.request.Request(
            self.API_URL,
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost:3000",
                "X-Title": "RAG System",
            },
            method="POST",
        )
        last_error = "unknown error"
        for attempt in range(self.max_retries):
            try:
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                break
            except urllib.error.HTTPError as exc:
                detail = exc.read().decode("utf-8", errors="replace")
                if exc.code == 401:
                    raise RuntimeError(
                        "OpenRouter rejected the API key (HTTP 401). "
                        "Check OPENROUTER_API_KEY."
                    ) from exc
                if exc.code == 403:
                    raise RuntimeError(
                        "OpenRouter access forbidden (HTTP 403) for the embeddings "
                        "endpoint. Check key permissions and model access."
                    ) from exc
                if exc.code in {402, 429, 500, 502, 503, 504, 529}:
                    last_error = f"HTTP {exc.code}: {detail[:200]}"
                else:
                    raise RuntimeError(
                        f"OpenRouter embeddings failed: HTTP {exc.code}: {detail[:300]}"
                    ) from exc
            except urllib.error.URLError as exc:
                last_error = str(exc.reason)
            time.sleep(min(2 ** attempt, 20))
        else:
            raise RuntimeError(f"OpenRouter embeddings unavailable: {last_error}")

        items = payload.get("data")
        if not isinstance(items, list) or len(items) != len(batch):
            raise RuntimeError(f"Unexpected embeddings response: {str(payload)[:300]}")
        vectors = [item["embedding"] for item in sorted(items, key=lambda i: i.get("index", 0))]
        for vector in vectors:
            if len(vector) != self.dimensions:
                raise RuntimeError(
                    f"Model {self.name} returned {len(vector)} dimensions, expected "
                    f"{self.dimensions}. Adjust --embedding-dimensions."
                )
        return vectors

    def embed(self, texts: list[str]) -> list[list[float]]:
        cleaned = [(text or " ")[:MAX_EMBEDDING_CHARS] for text in texts]
        vectors: list[list[float]] = []
        for start in range(0, len(cleaned), self.batch_size):
            vectors.extend(self._request(cleaned[start:start + self.batch_size]))
        return vectors
