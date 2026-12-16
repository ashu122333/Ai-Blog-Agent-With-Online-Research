import os
from typing import List

from langchain_tavily import TavilySearch


def _tavily_search(query: str, max_results: int = 3) -> List[dict]:
    """Search the web without interactive credential prompts."""
    if not os.getenv("TAVILY_API_KEY"):
        raise RuntimeError("TAVILY_API_KEY is not configured.")

    tool = TavilySearch(max_results=max_results)
    results = tool.invoke({"query": query})
    results = results.get("results", [])

    normalized: List[dict] = []
    for result in results or []:
        normalized.append(
            {
                "title": result.get("title") or "",
                "url": result.get("url") or "",
                "snippet": result.get("content") or result.get("snippet") or "",
                "published_at": result.get("published_date") or result.get("published_at"),
                "source": result.get("source"),
            }
        )
    return normalized
