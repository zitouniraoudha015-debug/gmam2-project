"""Small local hybrid retriever (dense + lexical) with date-window filtering.

Deliberately dependency-light: any callable `embed(list[str]) -> ndarray` works,
so the project's Qwen3 embedder (src/nlp/embeddings.py) plugs in unchanged, and
tests use the deterministic HashingEmbedder. A Qdrant backend can replace the
in-memory matrix later without changing this interface.

Retrieval is for finding CANDIDATE evidence about an anomaly window. Retrieved
text is never treated as verified.
"""
from __future__ import annotations

import hashlib
import math
import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import date

import numpy as np

_TOKEN = re.compile(r"\w+", re.UNICODE)


def tokenize(text: str) -> list[str]:
    return [t.lower() for t in _TOKEN.findall(text)]


class HashingEmbedder:
    """Deterministic bag-of-words hashing embedding (offline fallback / tests)."""
    def __init__(self, dim: int = 512):
        self.dim = dim

    def __call__(self, texts: list[str]) -> np.ndarray:
        out = np.zeros((len(texts), self.dim), dtype=np.float32)
        for i, t in enumerate(texts):
            for tok in tokenize(t):
                h = int(hashlib.md5(tok.encode("utf-8")).hexdigest(), 16)
                out[i, h % self.dim] += 1.0
        n = np.linalg.norm(out, axis=1, keepdims=True); n[n == 0] = 1
        return out / n


@dataclass
class Document:
    doc_id: str
    text: str
    published: date | None = None
    source: str = ""
    language: str = ""
    meta: dict = field(default_factory=dict)


class HybridRetriever:
    def __init__(self, embed, alpha: float = 0.6):
        self.embed, self.alpha = embed, alpha
        self.docs: list[Document] = []
        self._vecs: np.ndarray | None = None
        self._tf: list[Counter] = []
        self._df: Counter = Counter()

    def add(self, docs: list[Document]) -> None:
        seen = {d.doc_id for d in self.docs}
        new = [d for d in docs if d.doc_id not in seen]
        if not new:
            return
        v = np.asarray(self.embed([d.text for d in new]), dtype=np.float32)
        self._vecs = v if self._vecs is None else np.vstack([self._vecs, v])
        for d in new:
            c = Counter(tokenize(d.text)); self._tf.append(c); self._df.update(c.keys())
        self.docs.extend(new)

    def _bm25(self, q_tokens: list[str]) -> np.ndarray:
        n = len(self.docs); avg = sum(sum(c.values()) for c in self._tf) / max(n, 1)
        scores = np.zeros(n)
        for i, c in enumerate(self._tf):
            dl = sum(c.values())
            for t in q_tokens:
                if t in c:
                    idf = math.log(1 + (n - self._df[t] + 0.5) / (self._df[t] + 0.5))
                    scores[i] += idf * c[t] * 2.2 / (c[t] + 1.2 * (0.25 + 0.75 * dl / max(avg, 1)))
        return scores

    def search(self, query: str, k: int = 5, start: date | None = None, end: date | None = None):
        """Returns [(Document, score)] restricted to [start, end] (undated docs excluded
        when a window is given, because they cannot be tied to the anomaly window)."""
        if not self.docs:
            return []
        q = np.asarray(self.embed([query]), dtype=np.float32)[0]
        dense = self._vecs @ q
        lex = self._bm25(tokenize(query))
        if lex.max() > 0:
            lex = lex / lex.max()
        score = self.alpha * dense + (1 - self.alpha) * lex
        keep = []
        for i, d in enumerate(self.docs):
            if start or end:
                if d.published is None or (start and d.published < start) or (end and d.published > end):
                    continue
            keep.append(i)
        keep.sort(key=lambda i: -score[i])
        return [(self.docs[i], float(score[i])) for i in keep[:k]]
