"""Step 4: turn a ranked list of passages into a ranked list of thinkers.

score(t) = w_max * max_p s(p) + w_avg * mean(top-3 s(p)) + w_prof * sim(query, profile_t)

Passage scores are min-max normalised within the query so retriever / cross-encoder
scales don't matter. Profile similarity is cosine between the query embedding and the
embedding of the thinker's profile text (school + key ideas + life problem), also
min-max normalised. Profile-only thinkers (no free text) can only score via the profile.
"""
from dataclasses import dataclass, field

import numpy as np


@dataclass
class RankWeights:
    w_max: float = 0.5
    w_avg: float = 0.3
    w_prof: float = 0.2
    top_n: int = 3


def _minmax(x):
    x = np.asarray(x, dtype=float)
    if len(x) == 0:
        return x
    lo, hi = x.min(), x.max()
    return np.zeros_like(x) if hi - lo < 1e-9 else (x - lo) / (hi - lo)


@dataclass
class ThinkerScore:
    thinker: str
    score: float
    passage_max: float = 0.0
    passage_avg: float = 0.0
    profile_sim: float = 0.0
    passages: list = field(default_factory=list)   # [(passage_idx, normalised score)]


def rank_thinkers(hits, passages, profile_sims=None, weights=RankWeights(), use_profiles=True):
    """hits: [(passage_idx, score)] sorted best-first. profile_sims: {thinker: cosine}."""
    norm = _minmax([s for _, s in hits])
    by_thinker = {}
    for (idx, _), s in zip(hits, norm):
        by_thinker.setdefault(passages[idx]["thinker"], []).append((idx, float(s)))

    prof = {}
    if use_profiles and profile_sims:
        names = list(profile_sims)
        prof = dict(zip(names, _minmax([profile_sims[n] for n in names])))

    candidates = set(by_thinker) | (set(prof) if use_profiles else set())
    out = []
    for t in candidates:
        ps = sorted(by_thinker.get(t, []), key=lambda x: -x[1])
        pmax = ps[0][1] if ps else 0.0
        pavg = float(np.mean([s for _, s in ps[:weights.top_n]] + [0.0] * max(0, weights.top_n - len(ps)))) if ps else 0.0
        psim = prof.get(t, 0.0)
        w_prof = weights.w_prof if use_profiles else 0.0
        score = weights.w_max * pmax + weights.w_avg * pavg + w_prof * psim
        out.append(ThinkerScore(t, score, pmax, pavg, psim, ps))
    return sorted(out, key=lambda x: -x.score)
