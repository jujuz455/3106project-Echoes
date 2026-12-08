# Echoes

COMP 3106 A, Fall 2026, individual project by Runchen Zhao.

You type an idea about your life, and Echoes finds the philosophers and psychologists who had a similar idea. For each one it shows a passage from their own writing and how they dealt with the same problem in their life.

## Models

| Step | Model |
|---|---|
| Query rewriting and answer generation | Llama 3.1 8B, run locally with Ollama |
| Dense retrieval | `BAAI/bge-base-en-v1.5` + FAISS |
| Keyword retrieval | BM25 (`rank_bm25`) |
| Re-ranking | `cross-encoder/ms-marco-MiniLM-L-6-v2` |

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python -m echoes.data_prep download   # download 46 books from Project Gutenberg
python -m echoes.data_prep build      # clean and split them -> data/passages.jsonl
python scripts/build_index.py         # build the BM25 and FAISS indexes

brew install ollama                   # macOS; other systems: https://ollama.com
brew services start ollama
ollama pull llama3.1:8b
```

## Run the demo

```bash
ECHOES_LLM=ollama python app.py       # open http://127.0.0.1:7860
```

Without `ECHOES_LLM=ollama`, the demo still runs, but it skips query rewriting and shows a simple extractive answer instead.

## Reproduce the results

```bash
export ECHOES_LLM=ollama
python scripts/tune.py                                                         # tune on the tune split -> results/tuned_config.json
python scripts/evaluate.py --data data/eval/testset.jsonl --split test --ablations   # test split + ablations
python scripts/analyze.py                                                      # confidence intervals, significance, error analysis
python scripts/hallucination.py --n 50                                         # grounded vs LLM-only hallucination check
python scripts/user_test_summary.py                                            # summarise ratings from the demo
```

Results are saved in `results/`.
