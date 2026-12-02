"""Build (and cache) the BM25 and FAISS indexes, then load the cross-encoder once to cache it."""
import sys, time
sys.path.insert(0, ".")
from echoes.retrieval import load_passages, BM25Retriever, DenseRetriever

t = time.time(); P = load_passages(); print(f"{len(P)} passages")
BM25Retriever(P); print(f"bm25 done {time.time()-t:.0f}s")
DenseRetriever(P); print(f"dense done {time.time()-t:.0f}s")
from echoes.rerank import CrossEncoderReranker
CrossEncoderReranker(); print("cross-encoder cached")
