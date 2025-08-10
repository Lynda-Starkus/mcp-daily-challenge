
from fastapi import FastAPI, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from typing import List
import os
from dotenv import load_dotenv

from src.tools.search_web import search_web
from src.tools.fetch_readable import fetch_readable
from src.tools.summarize_with_citations import summarize_with_citations
from src.tools.save_markdown import save_markdown

load_dotenv()
app = FastAPI(title="HTTP Web Search Briefing Bot (Tavily Edition)")

def bearer_auth(request: Request):
    expected = os.getenv("MCP_HTTP_TOKEN", "")
    auth = request.headers.get("authorization") or request.headers.get("Authorization")
    if not expected:
        raise HTTPException(status_code=500, detail="Server misconfigured: MCP_HTTP_TOKEN not set")
    if not auth or not auth.lower().startswith("bearer ") or auth.split(" ", 1)[1] != expected:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return True

class SearchBody(BaseModel):
    query: str = Field(min_length=2)
    k: int = Field(default=5, ge=1, le=10)

class FetchBody(BaseModel):
    url: str

class Doc(BaseModel):
    title: str
    url: str
    text: str

class SummarizeBody(BaseModel):
    topic: str = Field(min_length=2)
    docs: List[Doc] = Field(min_items=2, max_items=5)

class SaveBody(BaseModel):
    filename: str
    content: str

@app.get("/tools")
def list_tools(_: bool = Depends(bearer_auth)):
    return {
        "tools": [
            {"name": "search_web", "inputSchema": {"query": "string", "k": "number"}},
            {"name": "fetch_readable", "inputSchema": {"url": "string"}},
            {"name": "summarize_with_citations", "inputSchema": {"topic": "string", "docs": "Array<{title,url,text}>"}},
            {"name": "save_markdown", "inputSchema": {"filename": "string", "content": "string"}}
        ]
    }

@app.post("/tools/search_web")
def route_search(body: SearchBody, _: bool = Depends(bearer_auth)):
    results = search_web(body.query, body.k)
    return {"results": results}

@app.post("/tools/fetch_readable")
def route_fetch(body: FetchBody, _: bool = Depends(bearer_auth)):
    try:
        doc = fetch_readable(body.url)
        return doc
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/tools/summarize_with_citations")
def route_summarize(body: SummarizeBody, _: bool = Depends(bearer_auth)):
    try:
        out = summarize_with_citations(body.topic, [d.model_dump() for d in body.docs])
        return out
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/tools/save_markdown")
def route_save(body: SaveBody, _: bool = Depends(bearer_auth)):
    try:
        path = save_markdown(body.filename, body.content)
        return {"path": path}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
