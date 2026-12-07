"""Summarise the user test (proposal §4.4) from results/user_test.csv written by app.py.

    python scripts/user_test_summary.py
"""
import csv
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from echoes.config import RESULTS_DIR  # noqa: E402

path = RESULTS_DIR / "user_test.csv"
if not path.exists():
    sys.exit(f"No ratings yet: {path} is created when someone submits a rating in app.py.")
rows = [r for r in csv.DictReader(open(path, encoding="utf-8"))]
rel = [int(r["relevance"]) for r in rows]
intr = [int(r["interest"]) for r in rows]
testers = defaultdict(int)
for r in rows:
    testers[r["tester"] or "(no name)"] += 1


def line(name, xs):
    sd = st.stdev(xs) if len(xs) > 1 else 0.0
    dist = " ".join(f"{k}:{xs.count(k)}" for k in range(1, 6))
    return f"{name:<11} mean {st.mean(xs):.2f}  sd {sd:.2f}  median {st.median(xs):g}   [{dist}]"


out = [f"User test: {len(rows)} ratings from {len(testers)} testers "
       f"({', '.join(f'{t}: {c}' for t, c in testers.items())})",
       line("Relevance", rel), line("Interest", intr), "", "Lowest-rated answers:"]
for r in sorted(rows, key=lambda r: int(r["relevance"]) + int(r["interest"]))[:5]:
    out.append(f"  rel {r['relevance']} int {r['interest']}  {r['query'][:70]}  -> {r['thinkers_shown']}"
               + (f"  ({r['comment']})" if r["comment"] else ""))
print("\n".join(out))
(RESULTS_DIR / "user_test_summary.txt").write_text("\n".join(out) + "\n")
