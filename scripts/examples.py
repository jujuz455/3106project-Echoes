"""Good and bad example cases for the report (proposal §4.5), picked from the test-split results.

Categories:
  A. good matches (correct thinker ranked #1)
  B. a Stoic and the Buddha come up together for the same idea
  C. query rewriting bridges old-translation wording (missed without rewriting, found with it)
  D. misses (gold thinker not in the top 5), with what went wrong

    ECHOES_LLM=ollama python scripts/examples.py      # rewrites come from the cache, no new LLM calls
Writes results/examples.md (a few candidates per category: pick the ones you like).
"""
import argparse
import json
import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from echoes.config import RESULTS_DIR  # noqa: E402
from echoes.pipeline import Echoes, load_tuned_config  # noqa: E402

STOICS = {"seneca", "epictetus", "marcus_aurelius"}


def snippet(text, n=60):
    w = text.split()
    return " ".join(w[:n]) + (" …" if len(w) > n else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results/eval_testset_test.json")
    ap.add_argument("--data", default="data/eval/testset.jsonl")
    ap.add_argument("--per", type=int, default=3, help="candidates per category")
    args = ap.parse_args()

    res = json.loads(Path(args.results).read_text())
    if "tuned" not in res:
        sys.exit("Run tune.py and evaluate.py --ablations first.")
    items = {x["id"]: x for x in map(json.loads, open(args.data, encoding="utf-8")) if x}
    rows = {r["id"]: r for r in res["tuned"]["rows"]}
    no_rw = {r["id"]: r for r in res["tuned - rewrite"]["rows"]}
    prio = lambda r: (items[r["id"]].get("source") != "manual", r["id"])   # hand-written first

    good = sorted([r for r in rows.values() if r["rank"] == 1], key=prio)
    stoic_buddha = sorted([r for r in rows.values() if "buddha" in r["top5"] and STOICS & set(r["top5"][:3])],
                          key=lambda r: (r["rank"] or 99, prio(r)))
    rewrite_fix = sorted([r for r in rows.values() if (r["rank"] or 99) <= 2 and (no_rw[r["id"]]["rank"] or 99) > 5],
                         key=lambda r: (r["rank"], prio(r)))
    misses = sorted([r for r in rows.values() if not r["rank"] or r["rank"] > 5], key=prio)
    # misses: prefer a spread of gold thinkers
    seen, spread = set(), []
    for r in misses:
        if r["gold"][0] not in seen:
            spread.append(r)
            seen.add(r["gold"][0])

    echoes = Echoes()
    cfg = load_tuned_config()
    names = lambda ts: ", ".join(echoes.profiles.get(t, {}).get("name", t) for t in ts)

    def case(r, show_gold_passage=False, compare_no_rewrite=False):
        it = items[r["id"]]
        ranked, trace = echoes.search(it["query"], cfg)
        top = ranked[0]
        out = [f"**“{it['query']}”**  ",
               f"`{r['id']}` · source: {it.get('source')} · gold: {names(r['gold'])} · gold rank: **{r['rank'] or '>100'}**  ",
               f"Top 5: {names(r['top5'])}  "]
        if compare_no_rewrite:
            out.append(f"Without rewriting the gold rank was **{no_rw[r['id']]['rank'] or 'not found'}** "
                       f"(top 3: {names(no_rw[r['id']]['top5'][:3])})  ")
        out.append(f"Rewritten query: *{trace['rewritten'][len(it['query']):].strip() or '(none)'}*")
        if top.passages:
            p = echoes.passages[top.passages[0][0]]
            out.append(f"\n> #1 {names([top.thinker])}, *{p['book']}*: {snippet(p['text'])}")
        if show_gold_passage:
            gold_hits = [(i, s) for i, s in trace["hits"] if echoes.passages[i]["thinker"] in r["gold"]]
            if gold_hits:
                p = echoes.passages[gold_hits[0][0]]
                pos = [i for i, _ in trace["hits"]].index(gold_hits[0][0]) + 1
                out.append(f"\n> Best gold passage (position {pos} of {len(trace['hits'])} retrieved), "
                           f"*{p['book']}*: {snippet(p['text'])}")
            else:
                out.append(f"\n> No passage by {names(r['gold'])} in the {len(trace['hits'])} retrieved passages.")
        return "\n".join(out) + "\n"

    md = ["# Example cases (test split, tuned config)", "",
          "Candidates picked automatically from `results/eval_testset_test.json`; choose the ones to show "
          "in the report. Passages are cut to 60 words.", ""]
    sections = [("A. Good matches (correct thinker ranked #1)", good, {}),
                ("B. A Stoic and the Buddha come up together", stoic_buddha, {}),
                ("C. Rewriting bridges old-translation wording", rewrite_fix, {"compare_no_rewrite": True}),
                ("D. Misses (gold thinker not in the top 5)", spread, {"show_gold_passage": True})]
    for title, rs, kw in sections:
        md += [f"## {title}", f"*{len(rs)} such cases in the test split.*", ""]
        md += [case(r, **kw) for r in rs[: args.per]] or ["(none)\n"]
    counts = {"good": len(good), "stoic+buddha": len(stoic_buddha), "rewrite_fix": len(rewrite_fix),
              "misses": len(misses)}
    md += ["## Counts", "", json.dumps(counts), ""]
    (RESULTS_DIR / "examples.md").write_text("\n".join(md), encoding="utf-8")
    print(f"{counts}\nsaved -> {RESULTS_DIR / 'examples.md'}")


if __name__ == "__main__":
    main()
