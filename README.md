# Echoes — matching personal ideas to historical philosophers and psychologists

COMP 3106 A (Fall 2026) individual project. A user types one of their own ideas; Echoes
returns the thinkers who had a similar idea, each with a passage from their own writing,
their era and school, the problem they faced in life, and what they did about it.

## Pipeline

| Step | Module | What it does |
|---|---|---|
| 1. Query rewriting | `echoes/rewrite.py` | LLM expands the casual sentence into older philosophical vocabulary (original kept). |
| 2. Retrieval | `echoes/retrieval.py` | BM25 baseline, dense (`bge-base-en-v1.5` + FAISS), hybrid via reciprocal rank fusion. |
| 3. Re-ranking | `echoes/rerank.py` | Cross-encoder (`ms-marco-MiniLM-L-6-v2`) re-scores top 50 against the *original* sentence. |
| 4. Thinker ranking | `echoes/thinker_rank.py` | `0.5·max + 0.3·top-3 mean + 0.2·profile similarity` (weights tunable). |
| 5. Grounded answer | `echoes/generate.py` | LLM writes the answer from numbered evidence only, citing `[P#]`/`[T#.field]`; quotes checked verbatim. |

`echoes/pipeline.py` wires it together; `PipelineConfig` switches every ablation on/off.

## Data

- **Texts** (`echoes/books.py`): 46 public-domain English translations from Project Gutenberg
  for 28 thinkers. `start`/`end` markers cut translator introductions, notes and indexes so
  passages contain only the thinker's own words (exception: Epicurus comes from Diogenes
  Laertius, Book X, which includes Epicurus' letters). → `data/passages.jsonl`
  (~21.7k passages, 200 words, 50 overlap).
- **Profiles** (`data/profiles/*.json`): 35 thinkers (7 are profile-only because their
  books are still under copyright: Adler, Frankl, Maslow, Rogers, Sartre, Camus, de Beauvoir).
  Each field has a source link. **All start with `"verified": false` — check each by hand.**

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m echoes.data_prep download     # ~46 books from the gutenberg.pglaf.org mirror
python -m echoes.data_prep build        # -> data/passages.jsonl
python scripts/build_index.py           # BM25 + FAISS + cross-encoder (cached in data/index/)
```

LLM backend (steps 1 and 5) is chosen with `ECHOES_LLM`:

```bash
export ECHOES_LLM=none        # default: no rewriting, extractive template answers
export ECHOES_LLM=anthropic   # Claude API; needs ANTHROPIC_API_KEY. Model: ECHOES_MODEL (default claude-opus-5-5)
export ECHOES_LLM=ollama      # local model, e.g. `ollama pull llama3.1:8b`; ECHOES_MODEL=llama3.1:8b
```

## Run

```bash
python app.py                                                     # Gradio demo
python scripts/evaluate.py --data data/eval/smoke.jsonl -v        # quick sanity check
ECHOES_LLM=ollama python scripts/make_testset.py                  # draft ~300 test sentences for hand review
ECHOES_LLM=ollama python scripts/tune.py                          # grid search on the TUNE split -> results/tuned_config.json
ECHOES_LLM=ollama python scripts/evaluate.py --data data/eval/testset.jsonl --split test --ablations
python scripts/analyze.py                                         # CIs, significance, per-thinker, confusions -> results/analysis/
ECHOES_LLM=ollama python scripts/hallucination.py --n 30          # grounded vs LLM-only quote check
```

`app.py` and `evaluate.py` use `results/tuned_config.json` when it exists ("tuned" configs).

## Evaluation plan (proposal §4)

1. Retrieval test — Top-1 / Top-5 / MRR on ~300 LLM-drafted + hand-checked sentences and ~50
   hand-written ones; deterministic 1/3 tune, 2/3 test split (`scripts/evaluate.py`).
2. Ablations — `--ablations` runs BM25 vs dense vs hybrid, ± rewriting, ± re-ranking, ± profiles.
3. Hallucination check — grounded answer vs LLM-only baseline (`generate.baseline_answer`),
   quotes auto-checked with `generate.check_quotes`, other claims checked by hand.
4. User test — 5–10 people rate relevance / interest 1–5.

`data/eval/smoke.jsonl` is a 30-sentence sanity set for development only — not the
hand-written test set for the report.
