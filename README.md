
# HTTP Web Search Briefing Bot — Python (FastAPI) — Tavily Edition

This repo is preconfigured to use **Tavily** as the free search API.

## Quick start (Codespaces or local)

```bash
cp .env.example .env
# edit .env and set TAVILY_API_KEY=... (free key), keep LLM_PROVIDER=mock for easiest run

uvicorn src.main:app --host 0.0.0.0 --port 3333 --reload

# in another terminal
python -m src.client.brief "Impacts of battery recycling on EV supply chains"
# -> Saved: out/brief_YYYY-MM-DD.md
```

## Endpoints
- `GET /tools` — list tools
- `POST /tools/search_web` — body `{ "query": string, "k": number }`
- `POST /tools/fetch_readable` — body `{ "url": string }`
- `POST /tools/summarize_with_citations` — body `{ "topic": string, "docs": [...] }`
- `POST /tools/save_markdown` — body `{ "filename": string, "content": string }`

All endpoints require header: `Authorization: Bearer <MCP_HTTP_TOKEN>`

## Notes
- Keep `LLM_PROVIDER=mock` for class demos. Switch to `ollama` or `lmstudio` if you want a real local LLM.
- Output files are written to `out/`.
