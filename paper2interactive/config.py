from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class LLMConfig:
    api_key: str | None
    base_url: str
    model: str


def load_llm_config() -> LLMConfig:
    return LLMConfig(
        api_key=os.getenv("P2I_LLM_API_KEY"),
        base_url=os.getenv("P2I_LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/"),
        model=os.getenv("P2I_LLM_MODEL", "gpt-4.1-mini"),
    )
