"""Disk cache for text embeddings: each distinct text is embedded once, ever."""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import numpy as np


class CachedEmbedder:
    def __init__(self, embed, path, batch_size: int = 128, save_every_batches: int = 20):
        self.embed, self.path = embed, Path(path)
        self.batch_size, self.save_every = batch_size, save_every_batches
        self.cache: dict[str, np.ndarray] = {}
        if self.path.exists():
            z = np.load(self.path, allow_pickle=False)
            self.cache = dict(zip(z["keys"].tolist(), z["vecs"]))

    @staticmethod
    def _key(text: str) -> str:
        return hashlib.md5(text.encode("utf-8")).hexdigest()

    def save(self) -> None:
        if not self.cache:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        np.savez(self.path, keys=np.array(list(self.cache.keys())), vecs=np.stack(list(self.cache.values())))

    def __call__(self, texts: list[str]) -> np.ndarray:
        keys = [self._key(t) for t in texts]
        first = {}
        for i, k in enumerate(keys):
            if k not in self.cache and k not in first:
                first[k] = i
        todo = list(first.values())
        for b, s in enumerate(range(0, len(todo), self.batch_size), 1):
            idx = todo[s:s + self.batch_size]
            vecs = np.asarray(self.embed([texts[i] for i in idx]), dtype=np.float32)
            for i, v in zip(idx, vecs):
                self.cache[keys[i]] = v
            print(f"  embedded {min(s + self.batch_size, len(todo))}/{len(todo)} new texts", file=sys.stderr)
            if b % self.save_every == 0:
                self.save()
        if todo:
            self.save()
        return np.stack([self.cache[k] for k in keys]) if keys else np.zeros((0, 0), dtype=np.float32)
