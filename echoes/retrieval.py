"""Step 2: passage retrieval. BM25 baseline, dense (sentence-embeddings + FAISS), and RRF hybrid."""
import json
import pickle
import re

import numpy as np

from .config import (BGE_QUERY_PREFIX, DENSE_MODEL, INDEX_DIR, PASSAGES,
                     RETRIEVE_K, RRF_K)

_TOKEN_RE = re.compile(r"[a-z]+")
# small English stopword list (keeps BM25 dependency-free)
STOP = set("""a an the and or but if of to in on at by for with from as is are was were be been being
it its this that these those i me my we our you your he him his she her they them their what which who
whom not no nor so than too very can will just do does did done have has had having into out up down
over under again further then once here there when where why how all any both each few more most other
some such only own same s t don should now am would could shall may might must thee thou thy thine ye
unto upon also yet one""".split())


def tokenize(text):
    return [w for w in _TOKEN_RE.findall(text.lower()) if w not in STOP and len(w) > 1]


def load_passages(path=PASSAGES):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f]


class BM25Retriever:
    name = "bm25"

    def __init__(self, passages):
        from rank_bm25 import BM25Okapi
        self.passages = passages
        self._cache = {}   # (query, k) -> hits; the eval/tuning re-runs the same queries
        cache = INDEX_DIR / "bm25.pkl"
        if cache.exists():
            with open(cache, "rb") as f:
                self.bm25 = pickle.load(f)
        else:
            self.bm25 = BM25Okapi([tokenize(p["text"]) for p in passages])
            INDEX_DIR.mkdir(parents=True, exist_ok=True)
            with open(cache, "wb") as f:
                pickle.dump(self.bm25, f)

    def search(self, query, k=RETRIEVE_K):
        key = (query, k)
        if key not in self._cache:
            self._cache[key] = self._search(query, k)
        return self._cache[key]

    def _search(self, query, k):
        scores = self.bm25.get_scores(tokenize(query))
        top = np.argpartition(-scores, min(k, len(scores) - 1))[:k]
        top = top[np.argsort(-scores[top])]
        return [(int(i), float(scores[i])) for i in top]


def _device():
    import torch
    if torch.cuda.is_available():
        return "cuda"
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"


class DenseRetriever:
    name = "dense"

    def __init__(self, passages, model_name=DENSE_MODEL):
        import faiss
        from sentence_transformers import SentenceTransformer
        self.passages = passages
        self.model_name = model_name
        self._cache = {}
        self.model = SentenceTransformer(model_name, device=_device())
        tag = model_name.split("/")[-1]
        idx_path = INDEX_DIR / f"faiss_{tag}.index"
        if idx_path.exists():
            self.index = faiss.read_index(str(idx_path))
            assert self.index.ntotal == len(passages), "FAISS index is stale - delete data/index/ and rebuild"
        else:
            emb = self.model.encode([p["text"] for p in passages], batch_size=64,
                                    show_progress_bar=True, normalize_embeddings=True,
                                    convert_to_numpy=True).astype("float32")
            self.index = faiss.IndexFlatIP(emb.shape[1])   # exact cosine search; fast enough for ~50k
            self.index.add(emb)
            INDEX_DIR.mkdir(parents=True, exist_ok=True)
            faiss.write_index(self.index, str(idx_path))

    def encode_query(self, query):
        q = BGE_QUERY_PREFIX + query if "bge" in self.model_name.lower() else query
        return self.model.encode([q], normalize_embeddings=True, convert_to_numpy=True).astype("float32")

    def search(self, query, k=RETRIEVE_K):
        key = (query, k)
        if key not in self._cache:
            scores, ids = self.index.search(self.encode_query(query), k)
            self._cache[key] = [(int(i), float(s)) for i, s in zip(ids[0], scores[0]) if i >= 0]
        return self._cache[key]


def rrf_fuse(rankings, k=RRF_K, top=RETRIEVE_K, weights=None):
    """(Weighted) reciprocal rank fusion: score(d) = sum_r w_r / (k + rank_r(d))."""
    weights = weights or [1.0] * len(rankings)
    fused = {}
    for w, ranking in zip(weights, rankings):
        for rank, (doc, _) in enumerate(ranking, start=1):
            fused[doc] = fused.get(doc, 0.0) + w / (k + rank)
    return sorted(fused.items(), key=lambda x: -x[1])[:top]


class HybridRetriever:
    name = "hybrid"

    def __init__(self, bm25, dense):
        self.bm25, self.dense = bm25, dense
        self.passages = dense.passages

    def search(self, query, k=RETRIEVE_K, w_dense=0.5):
        """w_dense = share of the fusion weight given to the dense ranking (0.5 = plain RRF)."""
        return rrf_fuse([self.bm25.search(query, k), self.dense.search(query, k)], top=k,
                        weights=[1.0 - w_dense, w_dense])
