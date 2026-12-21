"""Minimal OpenAI-compatible chat client with free-provider presets.

Free / local options: Groq, Google Gemini (OpenAI-compatible), OpenRouter free models,
and Ollama (runs on your own machine, so health data never leaves it).
"""

from __future__ import annotations

import os
from dataclasses import dataclass

PROVIDER_PRESETS = {
    "ollama": {"base_url": "http://localhost:11434/v1", "model": "llama3.2"},
    "groq": {"base_url": "https://api.groq.com/openai/v1", "model": "llama-3.3-70b-versatile"},
    "gemini": {"base_url": "https://generativelanguage.googleapis.com/v1beta/openai", "model": "gemini-2.0-flash"},
    "openrouter": {"base_url": "https://openrouter.ai/api/v1", "model": "meta-llama/llama-3.3-70b-instruct:free"},
}


@dataclass
class LLMConfig:
    base_url: str
    model: str
    api_key: str = ""
    timeout: float = 45.0

    @property
    def is_local(self) -> bool:
        return "localhost" in self.base_url or "127.0.0.1" in self.base_url

    @classmethod
    def from_env(cls) -> "LLMConfig | None":
        provider = os.environ.get("LLM_PROVIDER", "").strip().lower()
        preset = PROVIDER_PRESETS.get(provider, {})
        base_url = os.environ.get("LLM_BASE_URL") or preset.get("base_url", "")
        model = os.environ.get("LLM_MODEL") or preset.get("model", "")
        key = os.environ.get("LLM_API_KEY", "")
        if not base_url or not model:
            return None
        if not key and "localhost" not in base_url and "127.0.0.1" not in base_url:
            return None  # hosted providers need a key
        return cls(base_url.rstrip("/"), model, key)


def http_chat(cfg: LLMConfig, messages: list[dict], tools: list[dict]) -> dict:
    import requests

    headers = {"Content-Type": "application/json"}
    if cfg.api_key:
        headers["Authorization"] = f"Bearer {cfg.api_key}"
    resp = requests.post(f"{cfg.base_url}/chat/completions", headers=headers, timeout=cfg.timeout,
                         json={"model": cfg.model, "messages": messages, "tools": tools, "temperature": 0.2})
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]
