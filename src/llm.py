import os
from functools import lru_cache

from langchain_openrouter import ChatOpenRouter

MODEL = os.getenv("OPENROUTER_MODEL", "qwen/qwen3.5-9b")


@lru_cache(maxsize=1)
def get_model() -> ChatOpenRouter:
    """Create one reusable model client per application process."""
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY is not configured.")
    return ChatOpenRouter(
        model=MODEL,
        temperature=0.7,
        api_key=api_key,
    )
