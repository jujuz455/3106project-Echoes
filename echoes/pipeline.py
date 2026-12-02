"""The full Echoes pipeline, with switches for every ablation in the proposal."""
import json
from dataclasses import dataclass, field

import numpy as np

from .config import PROFILE_DIR, RERANK_K, RETRIEVE_K
from .llm import LLM
from .retrieval import (BM25Retriever, DenseRetriever, HybridRetriever,
                        load_passages)
from .thinker_rank import RankWeights, rank_thinkers


@dataclass
class PipelineConfig:
    retriever: str = "hybrid"        # bm25 | dense | hybrid
    rewrite: bool = True             # step 1 on/off
    rerank: bool = True              # step 3 on/off
    profiles: bool = True            # profile similarity in step 4 on/off
    weights: RankWeights = field(default_factory=RankWeights)


def load_profiles():
    profs = {}
    for p in sorted(PROFILE_DIR.glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        profs[d["id"]] = d
    return profs


def profile_text(p):
    return f"{p['name']}. {p['school']['text']}. Key ideas: {'; '.join(p['key_ideas'])}. {p['life_problem']['text']}"


class Echoes:
    """Loads everything once; `search()` can then be called with any PipelineConfig."""

    def __init__(self, llm=None, load_reranker=True):
        self.passages = load_passages()
        self.profiles = load_profiles()
        self.llm = llm or LLM()
        self.bm25 = BM25Retriever(self.passages)
        self.dense = DenseRetriever(self.passages)
        self.hybrid = HybridRetriever(self.bm25, self.dense)
        self.retrievers = {"bm25": self.bm25, "dense": self.dense, "hybrid": self.hybrid}
        self.reranker = None
        if load_reranker:
            from .rerank import CrossEncoderReranker
            self.reranker = CrossEncoderReranker()
        from .rewrite import QueryRewriter
        self.rewriter = QueryRewriter(self.llm)
        # profile embeddings, same model as dense retrieval
        self.prof_ids = list(self.profiles)
        self.prof_emb = self.dense.model.encode([profile_text(self.profiles[t]) for t in self.prof_ids],
                                                normalize_embeddings=True, convert_to_numpy=True)

    def profile_sims(self, query):
        q = self.dense.encode_query(query)[0]
        return dict(zip(self.prof_ids, (self.prof_emb @ q).tolist()))

    def search(self, query, cfg=PipelineConfig(), n_passages=RETRIEVE_K):
        trace = {"query": query}
        q = self.rewriter.rewrite(query) if (cfg.rewrite and self.llm.available) else query
        trace["rewritten"] = q
        hits = self.retrievers[cfg.retriever].search(q, n_passages)
        if cfg.rerank and self.reranker is not None:
            # re-rank against the ORIGINAL sentence (proposal step 3)
            hits = self.reranker.rerank(query, hits, self.passages, k=RERANK_K)
        sims = self.profile_sims(q) if cfg.profiles else None
        ranked = rank_thinkers(hits, self.passages, sims, cfg.weights, use_profiles=cfg.profiles)
        trace["hits"] = hits
        return ranked, trace

    def answer(self, query, cfg=PipelineConfig(), n_thinkers=3):
        from .generate import grounded_answer, template_answer
        ranked, trace = self.search(query, cfg)
        if self.llm.available:
            text, evidence = grounded_answer(self.llm, query, ranked, self.passages, self.profiles, n_thinkers)
            trace["evidence"] = evidence
        else:
            text = template_answer(query, ranked, self.passages, self.profiles, n_thinkers)
        return text, ranked, trace
