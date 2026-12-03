"""Retrieval test + ablations (proposal §4.1-4.2): Top-1, Top-5, MRR over thinkers.

    python scripts/evaluate.py --data data/eval/smoke.jsonl
    python scripts/evaluate.py --data data/eval/testset.jsonl --split test --ablations

Each line of the data file: {"id", "query", "gold": [thinker ids], "source", ...}.
Split: deterministic by id hash, 1/3 "tune" and 2/3 "test" (proposal §4.1).
"""
import argparse
import hashlib
import json
import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from echoes.config import RESULTS_DIR  # noqa: E402
from echoes.pipeline import Echoes, PipelineConfig, load_tuned_config  # noqa: E402

ABLATIONS = {
    "bm25":                 PipelineConfig(retriever="bm25", rewrite=False, rerank=False, profiles=False),
    "dense":                PipelineConfig(retriever="dense", rewrite=False, rerank=False, profiles=False),
    "hybrid":               PipelineConfig(retriever="hybrid", rewrite=False, rerank=False, profiles=False),
    "hybrid+rerank":        PipelineConfig(retriever="hybrid", rewrite=False, rerank=True, profiles=False),
    "hybrid+rerank+prof":   PipelineConfig(retriever="hybrid", rewrite=False, rerank=True, profiles=True),
    "full (+rewrite)":      PipelineConfig(retriever="hybrid", rewrite=True, rerank=True, profiles=True),
    "full - rerank":        PipelineConfig(retriever="hybrid", rewrite=True, rerank=False, profiles=True),
    "full - profiles":      PipelineConfig(retriever="hybrid", rewrite=True, rerank=True, profiles=False),
    "full, bm25 only":      PipelineConfig(retriever="bm25", rewrite=True, rerank=True, profiles=True),
    "full, dense only":     PipelineConfig(retriever="dense", rewrite=True, rerank=True, profiles=True),
}


def tuned_ablations():
    """Ablations around the config chosen by scripts/tune.py (empty if not tuned yet)."""
    t = load_tuned_config()
    if t is None:
        return {}
    out = {"tuned": t,
           "tuned - rewrite": replace(t, rewrite=False),
           "tuned - rerank": replace(t, rerank=False),
           "tuned - profiles": replace(t, profiles=False)}
    for r in ("bm25", "dense", "hybrid"):
        if r != t.retriever:
            out[f"tuned, {r} only" if r != "hybrid" else "tuned, hybrid"] = replace(t, retriever=r)
    return out


def split_of(item_id):
    return "tune" if int(hashlib.md5(item_id.encode()).hexdigest(), 16) % 3 == 0 else "test"


def load(path, split):
    items = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    if split != "all":
        items = [x for x in items if split_of(x["id"]) == split]
    return items


def evaluate(echoes, items, cfg, verbose=False):
    top1 = top5 = mrr = 0.0
    rows = []
    for it in items:
        ranked, trace = echoes.search(it["query"], cfg)
        names = [t.thinker for t in ranked]
        gold = set(it["gold"])
        rank = next((i + 1 for i, n in enumerate(names) if n in gold), None)
        top1 += rank == 1
        top5 += rank is not None and rank <= 5
        mrr += 1.0 / rank if rank else 0.0
        rows.append({"id": it["id"], "rank": rank, "top5": names[:5], "gold": it["gold"],
                     "source": it.get("source")})
        if verbose:
            mark = "✓" if rank == 1 else ("~" if rank and rank <= 5 else "✗")
            print(f"{mark} {it['id']:<6} rank={rank}  top3={names[:3]}  gold={it['gold']}  | {it['query'][:60]}")
    n = max(len(items), 1)
    return {"n": len(items), "top1": top1 / n, "top5": top5 / n, "mrr": mrr / n}, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/eval/smoke.jsonl")
    ap.add_argument("--split", default="all", choices=["all", "tune", "test"])
    ap.add_argument("--ablations", action="store_true", help="run every config in ABLATIONS")
    ap.add_argument("--configs", nargs="*", help="subset of ablation names to run")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args()

    items = load(args.data, args.split)
    echoes = Echoes()
    configs = {**ABLATIONS, **tuned_ablations()}
    default = "tuned" if "tuned" in configs else "full (+rewrite)"
    names = list(configs) if args.ablations else (args.configs or [default])
    if not echoes.llm.available:
        print("NOTE: ECHOES_LLM=none -> query rewriting is skipped; '+rewrite' configs equal their no-rewrite twins.\n")

    results = {}
    print(f"{'config':<22} {'n':>4} {'Top-1':>7} {'Top-5':>7} {'MRR':>7}")
    for name in names:
        m, rows = evaluate(echoes, items, configs[name], verbose=args.verbose)
        results[name] = {"metrics": m, "rows": rows}
        print(f"{name:<22} {m['n']:>4} {m['top1']:>7.3f} {m['top5']:>7.3f} {m['mrr']:>7.3f}")

    RESULTS_DIR.mkdir(exist_ok=True)
    out = RESULTS_DIR / f"eval_{Path(args.data).stem}_{args.split}.json"
    out.write_text(json.dumps(results, indent=1))
    print(f"\nsaved -> {out}")


if __name__ == "__main__":
    main()
