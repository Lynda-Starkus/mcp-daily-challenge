
import os, json, requests, re
from typing import List, Dict

def summarize_with_citations(topic: str, docs: List[Dict]):
    provider = os.getenv("LLM_PROVIDER", "mock")
    model = os.getenv("LLM_MODEL", "llama3")

    sys = (
        "You are a concise research assistant. "
        "Return JSON ONLY: {\"bullets\":[], \"sources\":[{\"i\":1,\"title\":\"\",\"url\":\"\"}]} "
        "Rules: exactly 5 bullets, each <=200 chars; use inline citations like [1] referencing sources[i]."
    )

    chunks = []
    for i, d in enumerate(docs, start=1):
        text = d.get("text", "")[:2000]
        chunks.append(f"[{i}] {d.get('title')} {d.get('url')}\n{text}")
    content = "\n\n".join(chunks)

    if provider == "ollama":
        base = os.getenv("LLM_BASE_URL_OLLAMA", "http://localhost:11434")
        r = requests.post(base + "/api/chat", json={
            "model": model,
            "stream": False,
            "messages": [
                {"role": "system", "content": sys},
                {"role": "user", "content": f"Topic: {topic}\n\nSources:\n{content}\n\nReturn JSON."}
            ]
        }, timeout=60)
        r.raise_for_status()
        txt = r.json().get("message", {}).get("content", "")
        return _safe_parse_json(txt, docs)

    elif provider == "lmstudio":
        base = os.getenv("LLM_BASE_URL_LMSTUDIO", "http://localhost:1234/v1")
        r = requests.post(base + "/chat/completions", json={
            "model": model,
            "messages": [
                {"role": "system", "content": sys},
                {"role": "user", "content": f"Topic: {topic}\n\nSources:\n{content}\n\nReturn JSON."}
            ],
            "temperature": 0.2
        }, timeout=60)
        r.raise_for_status()
        choices = r.json().get("choices", [])
        txt = (choices[0].get("message", {}) or {}).get("content", "") if choices else ""
        return _safe_parse_json(txt, docs)

    elif provider == "mock":
        bullets = []
        for i in range(5):
            d = docs[i % len(docs)]
            sentences = re.split(r"(?<=[.!?])\s+", d.get("text", ""))
            snippet = " ".join(sentences[:2]).strip()
            if len(snippet) > 200:
                snippet = snippet[:197] + "..."
            bullets.append(f"{snippet} [{(i % len(docs)) + 1}]")
        sources = [{"i": i+1, "title": d.get("title"), "url": d.get("url")} for i, d in enumerate(docs)]
        return {"bullets": bullets, "sources": sources}

    else:
        raise ValueError("LLM_PROVIDER must be one of: ollama | lmstudio | mock")

def _safe_parse_json(s: str, docs: List[Dict]):
    start, end = s.find("{"), s.rfind("}")
    if start == -1 or end == -1 or start >= end:
        return {"bullets": [], "sources": [{"i": i+1, "title": d.get("title"), "url": d.get("url")} for i, d in enumerate(docs)]}
    try:
        return json.loads(s[start:end+1])
    except Exception:
        return {"bullets": [], "sources": [{"i": i+1, "title": d.get("title"), "url": d.get("url")} for i, d in enumerate(docs)]}
