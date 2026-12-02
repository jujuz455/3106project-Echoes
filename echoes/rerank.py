"""Step 3: cross-encoder re-ranking of the top passages against the ORIGINAL user sentence."""
import numpy as np

from .config import RERANK_K, RERANK_MODEL
from .retrieval import _device


class CrossEncoderReranker:
    def __init__(self, model_name=RERANK_MODEL):
        from sentence_transformers import CrossEncoder
        self.model = CrossEncoder(model_name, device=_device())

    def rerank(self, query, hits, passages, k=RERANK_K):
        """hits: [(passage_idx, score)] -> top-k re-scored [(passage_idx, ce_score)]."""
        hits = hits[:k]
        if not hits:
            return []
        pairs = [(query, passages[i]["text"]) for i, _ in hits]
        scores = np.asarray(self.model.predict(pairs, batch_size=32, show_progress_bar=False))
        order = np.argsort(-scores)
        return [(hits[j][0], float(scores[j])) for j in order]
