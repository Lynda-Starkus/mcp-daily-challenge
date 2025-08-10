
import os, requests
from typing import List, Dict

UA = {'User-Agent': 'web-briefing-bot/1.0 (+https://example.com)'}

def search_web(query: str, k: int = 5) -> List[Dict]:
    key = os.getenv("TAVILY_API_KEY")
    if not key:
        raise ValueError("Missing TAVILY_API_KEY in environment. Get one at https://docs.tavily.com/ and set it in .env")

    r = requests.post("https://api.tavily.com/search",
                      json={"api_key": key, "query": query, "max_results": min(k, 10)},
                      timeout=15, headers=UA)
    try:
        r.raise_for_status()
    except requests.HTTPError:
        raise ValueError(f"Tavily error {r.status_code}: {r.text[:500]}")

    data = r.json()
    items = data.get("results", [])
    hits = [{
        "title": it.get("title") or it.get("url"),
        "url": it.get("url"),
        "snippet": it.get("content") or "",
        "source": "tavily"
    } for it in items]
    return hits[:k]
