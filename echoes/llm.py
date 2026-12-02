"""Thin LLM wrapper used for query rewriting (step 1) and grounded answers (step 5).

Backends (choose with env var ECHOES_LLM):
  anthropic  - Claude API via the official `anthropic` SDK. Model from ECHOES_MODEL
               (default claude-opus-5-5). Credentials: ANTHROPIC_API_KEY (or `ant auth login`).
  ollama     - a local model served by Ollama (e.g. `ollama pull llama3.1:8b`),
               native REST API at OLLAMA_HOST (default http://localhost:11434).
  none       - no LLM: query rewriting is skipped and answers are built from templates.
"""
import os

import requests


class LLM:
    def __init__(self, backend=None, model=None):
        self.backend = (backend or os.environ.get("ECHOES_LLM", "none")).lower()
        if self.backend == "anthropic":
            import anthropic
            self.client = anthropic.Anthropic()
            self.model = model or os.environ.get("ECHOES_MODEL", "claude-opus-5-5")
        elif self.backend == "ollama":
            self.host = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
            self.model = model or os.environ.get("ECHOES_MODEL", "llama3.1:8b")
        elif self.backend == "none":
            self.model = None
        else:
            raise ValueError(f"unknown LLM backend {self.backend!r}")

    @property
    def available(self):
        return self.backend != "none"

    def complete(self, system, user, max_tokens=2000, effort="low"):
        if self.backend == "anthropic":
            # Server-side refusal fallback is opt-in; "default" lets the API pick the fallback model.
            resp = self.client.beta.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=system,
                messages=[{"role": "user", "content": user}],
                output_config={"effort": effort},
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
            )
            if resp.stop_reason == "refusal":
                return ""
            return "".join(b.text for b in resp.content if b.type == "text").strip()
        if self.backend == "ollama":
            r = requests.post(f"{self.host}/api/chat", timeout=300, json={
                "model": self.model,
                "stream": False,
                "options": {"temperature": 0, "num_predict": max_tokens},
                "messages": [{"role": "system", "content": system},
                             {"role": "user", "content": user}],
            })
            r.raise_for_status()
            return r.json()["message"]["content"].strip()
        raise RuntimeError("LLM backend is 'none'")
