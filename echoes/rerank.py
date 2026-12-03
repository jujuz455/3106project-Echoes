"""Step 3: cross-encoder re-ranking of the top passages against the ORIGINAL user sentence.

`blend` mixes the cross-encoder score with the first-stage retrieval score (both min-max
normalised over the top-k): final = blend * ce + (1 - blend) * retrieval. blend=1.0 is pure
cross-encoder re-ranking; smaller values keep some of the retriever's opinion, which helps
when the cross-encoder (trained on web search, MS MARCO) is unsure about old texts.
"""
import numpy as np

from .config import RERANK_K, RERANK_MODEL
from .retrieval import _device


def _minmax(x):
    x = np.asarray(x, dtype=float)
    lo, hi = x.min(), x.max()
    return np.zeros_like(x) if hi - lo < 1e-9 else (x - lo) / (hi - lo)


class CrossEncoderReranker:
    def __init__(self, model_name=RERANK_MODEL):
        from sentence_transformers import CrossEncoder
        self.model = CrossEncoder(model_name, device=_device())
        self._cache = {}   # (query, passage_idx) -> cross-encoder score

    def scores(self, query, idxs, passages):
        todo = [i for i in idxs if (query, i) not in self._cache]
        if todo:
            pairs = [(query, passages[i]["text"]) for i in todo]
            s = self.model.predict(pairs, batch_size=32, show_progress_bar=False)
            self._cache.update({(query, i): float(x) for i, x in zip(todo, s)})
        return np.array([self._cache[(query, i)] for i in idxs])

    def rerank(self, query, hits, passages, k=RERANK_K, blend=1.0):
        """hits: [(passage_idx, score)] -> top-k re-scored [(passage_idx, final_score)]."""
        hits = hits[:k]
        if not hits:
            return []
        idxs = [i for i, _ in hits]
        ce = self.scores(query, idxs, passages)
        final = ce if blend >= 1.0 else blend * _minmax(ce) + (1 - blend) * _minmax([s for _, s in hits])
        order = np.argsort(-final)
        return [(idxs[j], float(final[j])) for j in order]
