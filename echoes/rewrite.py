"""Step 1: query rewriting - casual modern sentence -> philosophical vocabulary.

Modern speech ("it's all luck") and old translated texts ("fortune", "things not in our
power") use very different words, so we expand the query before retrieval. The
original sentence is kept and the expansion is appended, so BM25 still sees the user's
own words. Results are cached on disk because the eval re-runs the same queries.
"""
import hashlib
import json

from .config import DATA

SYSTEM = (
    "You help a search engine match a person's everyday thought to passages in classic "
    "philosophy, religious and psychology texts (Stoics, Plato, Confucius, Laozi, the Buddha, "
    "Montaigne, Spinoza, Schopenhauer, Nietzsche, Emerson, William James, Freud, Jung, ...), "
    "mostly read in 19th-century English translations."
)

PROMPT = """Rewrite the sentence below as a short list of the concepts and phrasings an old philosophical text would use for the same idea.

Rules:
- Output one line of 8-20 comma-separated keywords and short phrases, nothing else.
- Use the vocabulary of older translations where natural (e.g. "fortune", "the passions", "tranquillity of mind", "things in our power").
- Do NOT name any philosopher, school or book: describe the idea only.

Sentence: {query}"""

CACHE = DATA / "cache" / "rewrites.json"


class QueryRewriter:
    def __init__(self, llm):
        self.llm = llm
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        self.cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}

    def _key(self, q):
        return hashlib.sha1(f"{self.llm.backend}|{self.llm.model}|{q}".encode()).hexdigest()

    def expand(self, query):
        """Return the expansion terms only ('' if no LLM)."""
        if not self.llm.available:
            return ""
        k = self._key(query)
        if k not in self.cache:
            out = self.llm.complete(SYSTEM, PROMPT.format(query=query), max_tokens=1000)
            self.cache[k] = out.splitlines()[0].strip() if out else ""
            CACHE.write_text(json.dumps(self.cache, indent=0, ensure_ascii=False))
        return self.cache[k]

    def rewrite(self, query):
        exp = self.expand(query)
        return f"{query} {exp}".strip()
