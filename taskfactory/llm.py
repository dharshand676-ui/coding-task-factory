"""Optional LLM layer: temperature 0, on-disk cache keyed by content hash, and a JSONL audit log of every call."""
from __future__ import annotations

import importlib.util
import json
import os
import time
from typing import Callable, Optional

from .util import sha

DEFAULT_MODEL = os.environ.get("FACTORY_MODEL", "claude-sonnet-5-5")


class LLM:
    def __init__(self, model: str = DEFAULT_MODEL, cache_dir: str = ".factory_cache", temperature: float = 0.0,
                 complete_fn: Optional[Callable[[str, int], str]] = None):
        self.model, self.temperature, self.cache_dir = model, temperature, cache_dir
        self._fn = complete_fn
        os.makedirs(cache_dir, exist_ok=True)

    @staticmethod
    def available() -> bool:
        return bool(os.environ.get("ANTHROPIC_API_KEY")) and importlib.util.find_spec("anthropic") is not None

    def _call_api(self, prompt: str, max_tokens: int) -> str:
        import anthropic
        client = anthropic.Anthropic()
        msg = client.messages.create(model=self.model, max_tokens=max_tokens, temperature=self.temperature,
                                     messages=[{"role": "user", "content": prompt}])
        return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")

    def complete(self, prompt: str, max_tokens: int = 4096, cache_salt: str = "") -> str:
        key = sha({"m": self.model, "t": self.temperature, "p": prompt, "n": max_tokens, "s": cache_salt}, 32)
        path = os.path.join(self.cache_dir, key + ".json")
        cached = os.path.exists(path)
        if cached:
            with open(path, encoding="utf-8") as fh:
                text = json.load(fh)["text"]
        else:
            text = self._fn(prompt, max_tokens) if self._fn else self._call_api(prompt, max_tokens)
            with open(path, "w", encoding="utf-8") as fh:
                json.dump({"text": text}, fh)
        with open(os.path.join(self.cache_dir, "calls.jsonl"), "a", encoding="utf-8") as log:
            log.write(json.dumps({"ts": round(time.time(), 1), "key": key, "model": self.model, "cached": cached,
                                  "prompt_sha": sha(prompt), "response_sha": sha(text)}) + "\n")
        return text
