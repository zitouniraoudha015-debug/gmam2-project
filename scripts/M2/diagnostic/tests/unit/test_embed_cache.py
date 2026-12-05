import numpy as np

from src.rag.cache import CachedEmbedder


class Counting:
    def __init__(self): self.n = 0
    def __call__(self, texts):
        self.n += len(texts)
        return np.array([[len(t), t.count("a")] for t in texts], dtype=np.float32)


def test_each_text_embedded_once_and_persisted(tmp_path):
    base, p = Counting(), tmp_path / "c.npz"
    e = CachedEmbedder(base, p, batch_size=2)
    v = e(["abc", "aaa", "abc", "zz"])
    assert base.n == 3 and v.shape == (4, 2) and (v[0] == v[2]).all()
    base2 = Counting(); e2 = CachedEmbedder(base2, p)         # new process: loads from disk
    assert (e2(["aaa", "zz"]) == v[[1, 3]]).all() and base2.n == 0
    e2(["new text"]); assert base2.n == 1
