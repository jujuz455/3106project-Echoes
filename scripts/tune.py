"""Tune the pipeline on the TUNE split only (proposal §4.1: 1/3 tune, 2/3 test).

Stage 1: retriever (bm25 / dense / hybrid with dense share w_dense) x rewrite on/off x
         re-ranking (off, or cross-encoder blended with the retrieval score) - default weights.
Stage 2: thinker-ranking weights (w_max, w_avg, w_prof on a 0.1 grid summing to 1, top_n)
         for the best stage-1 configs.
Selection metric: MRR (ties -> Top-1). The winner is saved to results/tuned_config.json and
is then used by evaluate.py ("tuned" configs) and app.py. Never look at the test split here.

    ECHOES_LLM=ollama python scripts/tune.py
"""
import argparse
import itertools
import json
import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from echoes.config import RESULTS_DIR  # noqa: E402
from echoes.pipeline import TUNED_PATH, Echoes, PipelineConfig  # noqa: E402
from echoes.thinker_rank import RankWeights  # noqa: E402
from evaluate import evaluate, load  # noqa: E402


def label(cfg):
    r = cfg.retriever if cfg.retriever != "hybrid" else f"hybrid(wd={cfg.w_dense})"
    rr = f"rerank(b={cfg.rerank_blend})" if cfg.rerank else "no-rerank"
    w = cfg.weights
    return (f"{r} {'rewrite' if cfg.rewrite else 'no-rewrite'} {rr} "
            f"w=({w.w_max},{w.w_avg},{w.w_prof}) n={w.top_n}")


def stage1_configs():
    retr = [("bm25", 0.5), ("dense", 0.5)] + [("hybrid", wd) for wd in (0.3, 0.5, 0.7, 0.85)]
    rer = [(False, 1.0)] + [(True, b) for b in (0.25, 0.5, 0.75, 1.0)]
    for (r, wd), rw, (rk, b) in itertools.product(retr, (False, True), rer):
        yield PipelineConfig(retriever=r, w_dense=wd, rewrite=rw, rerank=rk, rerank_blend=b, profiles=True)


def weight_grid():
    for a in range(11):
        for b in range(11 - a):
            c = 10 - a - b
            for n in (1, 3, 5):
                if b == 0 and n != 3:      # top_n is irrelevant when w_avg = 0
                    continue
                yield RankWeights(w_max=a / 10, w_avg=b / 10, w_prof=c / 10, top_n=n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/eval/testset.jsonl")
    ap.add_argument("--keep", type=int, default=5, help="stage-1 configs carried into stage 2")
    args = ap.parse_args()

    items = load(args.data, "tune")
    echoes = Echoes()
    if not echoes.llm.available:
        sys.exit("Set ECHOES_LLM=ollama so the rewrite on/off choice is real.")
    key = lambda m: (m["mrr"], m["top1"])

    print(f"tune split: {len(items)} items\n\nStage 1")
    s1 = []
    for cfg in stage1_configs():
        m, _ = evaluate(echoes, items, cfg)
        s1.append((m, cfg))
        print(f"  {m['top1']:.3f} {m['top5']:.3f} {m['mrr']:.3f}  {label(cfg)}")
    s1.sort(key=lambda x: key(x[0]), reverse=True)

    print(f"\nStage 2 (weights) for top {args.keep} stage-1 configs")
    s2 = []
    for _, base in s1[: args.keep]:
        for w in weight_grid():
            cfg = replace(base, weights=w, profiles=w.w_prof > 0)
            m, _ = evaluate(echoes, items, cfg)
            s2.append((m, cfg))
    s2.sort(key=lambda x: key(x[0]), reverse=True)
    for m, cfg in s2[:15]:
        print(f"  {m['top1']:.3f} {m['top5']:.3f} {m['mrr']:.3f}  {label(cfg)}")

    best_m, best = max(s1[:1] + s2[:1], key=lambda x: key(x[0]))
    RESULTS_DIR.mkdir(exist_ok=True)
    TUNED_PATH.write_text(json.dumps({"config": best.to_dict(), "tune_metrics": best_m,
                                      "n_tune": len(items)}, indent=1))
    log = {"stage1": [{"metrics": m, "config": c.to_dict()} for m, c in s1],
           "stage2_top50": [{"metrics": m, "config": c.to_dict()} for m, c in s2[:50]]}
    (RESULTS_DIR / "tuning_log.json").write_text(json.dumps(log, indent=1))
    print(f"\nBEST on tune: Top-1 {best_m['top1']:.3f}  Top-5 {best_m['top5']:.3f}  MRR {best_m['mrr']:.3f}")
    print(f"  {label(best)}\nsaved -> {TUNED_PATH}")


if __name__ == "__main__":
    main()
