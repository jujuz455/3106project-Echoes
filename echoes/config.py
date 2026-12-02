from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RAW_DIR = DATA / "raw"
PROFILE_DIR = DATA / "profiles"
EVAL_DIR = DATA / "eval"
INDEX_DIR = DATA / "index"
PASSAGES = DATA / "passages.jsonl"
RESULTS_DIR = ROOT / "results"

# Chunking (proposal: ~200-word passages, 50-word overlap)
CHUNK_WORDS = 200
CHUNK_OVERLAP = 50
MIN_CHUNK_WORDS = 40

# Models
DENSE_MODEL = "BAAI/bge-base-en-v1.5"          # alt: "sentence-transformers/all-MiniLM-L6-v2"
RERANK_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"
BGE_QUERY_PREFIX = "Represent this sentence for searching relevant passages: "

# Retrieval depths
RETRIEVE_K = 100      # candidates from each retriever
RERANK_K = 50         # passages re-scored by the cross-encoder
RRF_K = 60            # reciprocal rank fusion constant (Cormack et al., 2009)
