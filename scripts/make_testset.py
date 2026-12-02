"""Draft the ~300-sentence retrieval test set (proposal §4.1) for HAND REVIEW.

For each thinker with texts, sample key passages (ones that score well against the
thinker's own key ideas), and ask the LLM to restate the idea as something a person
might say today, WITHOUT reusing distinctive words from the passage.

Output: data/eval/testset_draft.jsonl. Review every line by hand: fix or delete bad
ones, add other thinkers to "gold" when the idea clearly fits them too, then save the
reviewed file as data/eval/testset.jsonl.

    ECHOES_LLM=anthropic python scripts/make_testset.py --per-thinker 11
"""
import argparse
import json
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from echoes.config import EVAL_DIR  # noqa: E402
from echoes.llm import LLM  # noqa: E402
from echoes.pipeline import load_profiles  # noqa: E402
from echoes.retrieval import DenseRetriever, load_passages, tokenize  # noqa: E402

SYSTEM = "You write realistic test data for a search engine evaluation."
PROMPT = """Here is a passage from {name}:

\"\"\"{text}\"\"\"

Write ONE sentence (8-25 words) that an ordinary person today might say or type, expressing the core idea of this passage as their own thought or feeling.
Rules:
- Use everyday modern English, first person if natural.
- Do NOT reuse distinctive words from the passage (no key nouns or rare words), and do not name any thinker, school, book or religion.
- Output only the sentence."""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-thinker", type=int, default=11)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    llm = LLM()
    if not llm.available:
        sys.exit("Set ECHOES_LLM=anthropic or ollama to draft sentences.")
    random.seed(args.seed)
    passages = load_passages()
    profiles = load_profiles()
    dense = DenseRetriever(passages)

    out_path = EVAL_DIR / "testset_draft.jsonl"
    n = 0
    with open(out_path, "w", encoding="utf-8") as out:
        for tid, prof in profiles.items():
            idxs = [i for i, p in enumerate(passages) if p["thinker"] == tid]
            if not idxs:
                continue
            # "key passages": closest to the thinker's key ideas, then sample for variety
            q = dense.model.encode(prof["key_ideas"], normalize_embeddings=True)
            emb = np.vstack([dense.index.reconstruct(i) for i in idxs])
            best = (emb @ q.T).max(axis=1)
            pool = [idxs[j] for j in np.argsort(-best)[: args.per_thinker * 3]]
            for k, i in enumerate(random.sample(pool, min(args.per_thinker, len(pool)))):
                p = passages[i]
                sent = llm.complete(SYSTEM, PROMPT.format(name=prof["name"], text=p["text"]), max_tokens=1000)
                sent = sent.strip().strip('"').splitlines()[0] if sent else ""
                overlap = sorted(set(tokenize(sent)) & set(tokenize(p["text"])))
                rec = {"id": f"g_{tid}_{k}", "query": sent, "gold": [tid], "source": "llm_draft",
                       "passage_id": p["id"], "word_overlap": overlap, "reviewed": False}
                out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                n += 1
                print(f"{tid:<16} {sent}")
    print(f"\n{n} drafts -> {out_path}  (review by hand, then save as testset.jsonl)")


if __name__ == "__main__":
    main()
