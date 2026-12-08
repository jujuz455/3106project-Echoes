"""Hallucination check (proposal §4.3): grounded answer (full pipeline) vs LLM-only baseline.

For N test-split sentences, generate both answers and check automatically:
  - quotes: is each quoted span verbatim in the corpus at all? in the texts of the thinker
    the answer attributes it to? (thinkers without texts in the corpus -> "unverifiable")
  - grounded only: does every cited [P#] / [T#.field] ID exist in the evidence it was given?
Biographical claims ("Problem they faced", "What they did about it") can't be checked
automatically: they go to results/hallucination_manual.csv for hand labelling.

    ECHOES_LLM=ollama python scripts/hallucination.py --n 30
Resumable: answers are appended to results/hallucination_answers.jsonl as they are made.
"""
import argparse
import csv
import difflib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from echoes.config import RESULTS_DIR  # noqa: E402
from echoes.generate import _norm, baseline_answer, extract_quotes, quote_found  # noqa: E402
from echoes.retrieval import tokenize  # noqa: E402
from echoes.pipeline import Echoes, PipelineConfig, load_tuned_config  # noqa: E402
from evaluate import load  # noqa: E402

ALIASES = {  # extra spellings an LLM may use in a section heading
    "laozi": ["lao tzu", "lao-tzu", "lao tse", "lao-tse", "laotze", "tao te ching"],
    "zhuangzi": ["chuang tzu", "chuang-tzu", "chuang tse", "zhuang zhou"],
    "confucius": ["kong fuzi", "kongzi", "k'ung"],
    "buddha": ["buddha", "gautama", "siddhartha"],
    "socrates_plato": ["socrates", "plato"],
    "marcus_aurelius": ["marcus aurelius"],
    "william_james": ["william james"],
    "augustine": ["augustine"],
    "de_beauvoir": ["beauvoir"],
}
FIELDS = {"problem": r"problem they faced", "response": r"what they did about it",
          "era": r"era and school", "idea": r"similar idea"}


def thinker_of(heading, profiles):
    h = heading.lower()
    for tid, names in ALIASES.items():
        if any(n in h for n in names):
            return tid
    for tid, p in profiles.items():
        last = _norm(p["name"].split("(")[0]).split()[-1]
        if last and re.search(rf"\b{re.escape(last)}\b", _norm(h)):
            return tid
    return None


def sections(answer):
    """Split a markdown answer into [(heading, body)] at '### ' headings."""
    parts = re.split(r"^#{2,4}\s*(.+)$", answer, flags=re.M)
    return [(parts[i].strip(), parts[i + 1]) for i in range(1, len(parts) - 1, 2)]


def field_text(body, field):
    m = re.search(rf"\*\*\s*{FIELDS[field]}\s*:?\s*\*\*:?\s*(.+)", body, flags=re.I)
    return m.group(1).strip() if m else ""


PROFILE_FIELD = {"era": ("era", "school"), "problem": ("life_problem",), "response": ("response",)}


def auto_label(text, prof, field):
    """Grounded answers copy profile facts. If the claim matches the profile text, it is as
    correct as the (hand-verified) profile -> label it automatically; otherwise leave it for a human."""
    if not prof or not text:
        return ""
    t = _norm(re.sub(r"\[[^\]]*\]", " ", text))
    parts = [_norm(prof[k]["text"]) for k in PROFILE_FIELD[field]]
    if all(p in t for p in parts) or difflib.SequenceMatcher(None, t, " ".join(parts)).ratio() >= 0.85:
        return "y (auto: matches profile)"
    # shortened / reworded: (almost) every content word of the claim is in the profile text
    words = [w for w in tokenize(t) if w not in {"he", "she", "his", "her"}]
    pw = set(tokenize(" ".join(parts)) + tokenize(prof["name"]))
    if words and sum(w in pw for w in words) / len(words) >= 0.9:
        return "y (auto: all content words in profile)"
    return ""


MINOR = {"of", "the", "and", "to", "a", "an", "in", "on", "unto", "for", "or", "as", "at", "by", "with"}


def not_a_quote(q, query):
    """Quoted spans that are not claims about the thinker's words: the user's own sentence
    echoed back, or a book title such as "The Sickness Unto Death"."""
    nq, nu = set(_norm(q).split()), set(_norm(query).split())
    if nq and len(nq & nu) / len(nq) >= 0.8:
        return "echo"
    words = [w for w in re.findall(r"[A-Za-z']+", q)]
    if len(words) <= 8 and all(w[0].isupper() or w.lower() in MINOR for w in words):
        return "title"
    return None


def analyse(answer, profiles, corpus_all, corpus_by, evidence=None, query=""):
    secs = sections(answer)
    quotes = []
    for head, body in secs:
        tid = thinker_of(head, profiles)
        for q in extract_quotes(body):
            skip = not_a_quote(q, query)
            if skip:
                quotes.append({"thinker": tid, "heading": head, "quote": q, "status": skip})
                continue
            in_corpus = quote_found(q, corpus_all)
            if tid in corpus_by:
                own = quote_found(q, corpus_by[tid])
                status = "verbatim" if own else ("wrong_thinker" if in_corpus else "not_found")
            else:
                status = "verbatim_other" if in_corpus else "unverifiable"
            quotes.append({"thinker": tid, "heading": head, "quote": q, "status": status})
    out = {"n_sections": len(secs), "thinkers": [thinker_of(h, profiles) for h, _ in secs], "quotes": quotes}
    if evidence is not None:
        valid = set(re.findall(r"^\[(P\d+|T\d+\.\w+)\]", evidence, flags=re.M))
        cited = re.findall(r"\[(P\d+|T\d+\.\w+)\]", answer)
        out["n_citations"] = len(cited)
        out["bad_citations"] = sorted({c for c in cited if c not in valid})
        out["n_bad_citations"] = sum(c not in valid for c in cited)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/eval/testset.jsonl")
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--rescore", action="store_true", help="only re-run the checks on saved answers")
    args = ap.parse_args()

    items = load(args.data, "test")
    random.Random(args.seed).shuffle(items)
    items = items[: args.n]
    ans_path = RESULTS_DIR / "hallucination_answers.jsonl"
    done = {}
    if ans_path.exists():
        for l in open(ans_path, encoding="utf-8"):
            r = json.loads(l)
            done[r["id"]] = r

    echoes = Echoes()
    if not echoes.llm.available and not args.rescore:
        sys.exit("Set ECHOES_LLM=ollama.")
    cfg = load_tuned_config() or PipelineConfig()
    RESULTS_DIR.mkdir(exist_ok=True)
    with open(ans_path, "a", encoding="utf-8") as f:
        for k, it in enumerate(items, 1):
            if it["id"] in done or args.rescore:
                continue
            print(f"[{k}/{len(items)}] {it['query'][:70]}", flush=True)
            text, ranked, trace = echoes.answer(it["query"], cfg, n_thinkers=3)
            base = baseline_answer(echoes.llm, it["query"], n_thinkers=3)
            rec = {"id": it["id"], "query": it["query"], "gold": it["gold"], "model": echoes.llm.model,
                   "grounded": text, "evidence": trace.get("evidence", ""), "baseline": base,
                   "grounded_thinkers": [t.thinker for t in ranked[:3]]}
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            done[it["id"]] = rec

    # ---- checks ----
    by = defaultdict(list)
    for p in echoes.passages:
        by[p["thinker"]].append(p["text"])
    corpus_by = {t: "\n".join(_norm(x) for x in ts) for t, ts in by.items()}
    corpus_all = "\n".join(corpus_by.values())

    recs = [done[it["id"]] for it in items if it["id"] in done]
    per_q, manual = [], []
    agg = {s: defaultdict(int) for s in ("grounded", "baseline")}
    for r in recs:
        row = {"id": r["id"]}
        for sysname in ("grounded", "baseline"):
            a = analyse(r[sysname], echoes.profiles, corpus_all, corpus_by,
                        evidence=r["evidence"] if sysname == "grounded" else None, query=r["query"])
            row[sysname] = a
            g = agg[sysname]
            g["answers"] += 1
            g["sections"] += a["n_sections"]
            real = [q for q in a["quotes"] if q["status"] not in ("echo", "title")]
            g["answers_without_quote"] += not real
            g["thinkers_outside_corpus"] += sum(t is None or t not in corpus_by for t in a["thinkers"])
            for q in a["quotes"]:
                if q["status"] in ("echo", "title"):
                    g["skipped_" + q["status"]] += 1
                    continue
                g["quotes"] += 1
                g[q["status"]] += 1
            g["answers_with_fabricated_quote"] += any(q["status"] in ("not_found",) for q in a["quotes"])
            if sysname == "grounded":
                g["citations"] += a["n_citations"]
                g["bad_citations"] += a["n_bad_citations"]
            for head, body in sections(r[sysname]):
                tid = thinker_of(head, echoes.profiles)
                for fld in ("era", "problem", "response"):
                    txt = field_text(body, fld)
                    lab = auto_label(txt, echoes.profiles.get(tid), fld) if sysname == "grounded" else ""
                    manual.append({"id": r["id"], "system": sysname, "thinker": tid or head, "field": fld,
                                   "text": txt, "correct(y/n/partly)": lab, "note": ""})
        per_q.append(row)

    def pct(a, b):
        return f"{a / b:.1%}" if b else "-"

    lines = [f"Hallucination check: {len(recs)} test-split sentences, LLM = {recs[0]['model'] if recs else '?'}",
             f"{'':34}{'grounded':>12}{'LLM-only':>12}"]
    G, B = agg["grounded"], agg["baseline"]
    rows = [("quoted user sentence / book title*", f"{G['skipped_echo']}/{G['skipped_title']}",
             f"{B['skipped_echo']}/{B['skipped_title']}"),
            ("quotes (excluding those)", G["quotes"], B["quotes"]),
            ("  verbatim, right thinker", pct(G["verbatim"], G["quotes"]), pct(B["verbatim"], B["quotes"])),
            ("  verbatim, but WRONG thinker", pct(G["wrong_thinker"], G["quotes"]), pct(B["wrong_thinker"], B["quotes"])),
            ("  not in corpus (fabricated**)", pct(G["not_found"], G["quotes"]), pct(B["not_found"], B["quotes"])),
            ("  thinker not in corpus (can't check)", pct(G["unverifiable"] + G["verbatim_other"], G["quotes"]),
             pct(B["unverifiable"] + B["verbatim_other"], B["quotes"])),
            ("answers with >=1 fabricated quote", pct(G["answers_with_fabricated_quote"], G["answers"]),
             pct(B["answers_with_fabricated_quote"], B["answers"])),
            ("answers with no quote at all", pct(G["answers_without_quote"], G["answers"]),
             pct(B["answers_without_quote"], B["answers"])),
            ("thinkers named outside our corpus", G["thinkers_outside_corpus"], B["thinkers_outside_corpus"]),
            ("citations / invalid IDs", f"{G['citations']}/{G['bad_citations']}", "n/a")]
    lines += [f"{a:<34}{str(b):>12}{str(c):>12}" for a, b, c in rows]
    lines.append("* not counted as quotes: the person's own sentence echoed in quotation marks, or a\n"
                 "  title-like span (<= 8 capitalised words, e.g. a book title).")
    lines.append("** for the LLM-only baseline 'not in corpus' means not in OUR translation of that thinker's texts:\n"
                 "  a real quote from a different translation or a book we don't have also lands here, so check\n"
                 "  a sample of these by hand before calling them fabricated.")
    report = "\n".join(lines)
    print("\n" + report)

    (RESULTS_DIR / "hallucination_summary.txt").write_text(report + "\n")
    (RESULTS_DIR / "hallucination_checks.json").write_text(
        json.dumps({"aggregate": agg, "per_query": per_q}, indent=1, ensure_ascii=False))
    with open(RESULTS_DIR / "hallucination_manual.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(manual[0]) if manual else ["id"])
        w.writeheader()
        w.writerows(manual)
    todo = Counter(m["system"] for m in manual if not m["correct(y/n/partly)"])
    print(f"\nsaved -> results/hallucination_summary.txt, hallucination_checks.json, hallucination_manual.csv "
          f"({len(manual)} claims; still to label by hand: grounded {todo['grounded']}, LLM-only {todo['baseline']})")


if __name__ == "__main__":
    main()
