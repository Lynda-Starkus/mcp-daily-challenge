import os, sys, requests, urllib.parse, datetime
from dotenv import load_dotenv
load_dotenv()

BASE = f"http://localhost:{os.getenv('PORT', '3333')}"
AUTH = {"Authorization": f"Bearer {os.getenv('MCP_HTTP_TOKEN', '')}"}
HEADERS = {**AUTH, "Content-Type": "application/json"}

# Avoid known paywalls/heavy blockers for classroom demos
BLOCKLIST = {
    "sciencedirect.com", "link.springer.com", "jstor.org", "doi.org",
    "wsj.com", "ft.com", "bloomberg.com", "economist.com"
}

def hostname(u: str) -> str:
    try:
        h = urllib.parse.urlparse(u).hostname or ""
        return h.lower().lstrip("www.")
    except Exception:
        return ""

def main():
    topic = " ".join(sys.argv[1:]).strip()
    if not topic:
        print("Usage: python -m src.client.brief \"<topic>\"")
        sys.exit(1)

    # 1) search
    s = requests.post(f"{BASE}/tools/search_web", json={"query": topic, "k": 10}, headers=HEADERS, timeout=30)
    if s.status_code != 200:
        print("Search error:", s.text)
        sys.exit(1)
    results = s.json().get("results", [])

    # 2) fetch: try results until we collect up to 3 docs from distinct, non-blocklisted domains
    docs = []
    seen = set()
    for r in results:
        h = hostname(r.get("url", ""))
        if not h or h in seen or h in BLOCKLIST:
            continue
        try:
            d = requests.post(f"{BASE}/tools/fetch_readable", json={"url": r["url"]}, headers=HEADERS, timeout=60)
            if d.status_code == 200:
                payload = d.json()
                docs.append({"title": payload["title"], "url": payload["url"], "text": payload["text"]})
                seen.add(h)
            else:
                continue
        except Exception:
            continue
        if len(docs) >= 3:
            break

    if len(docs) < 2:
        print("Could not assemble enough readable sources (>=2). Try a broader topic.")
        sys.exit(1)

    # 3) summarize
    sumr = requests.post(f"{BASE}/tools/summarize_with_citations",
                         json={"topic": topic, "docs": docs}, headers=HEADERS, timeout=120)
    if sumr.status_code != 200:
        print("Summarize error:", sumr.text)
        sys.exit(1)
    out = sumr.json()

    # 4) markdown
    lines = [f"- {b}" for b in out.get("bullets", [])]
    sources = [f"- [{s['i']}] {s['title']} — {s['url']}" for s in out.get("sources", [])]
    md = "# Brief: {topic}\\n\\n{bullets}\\n\\n## Sources\\n{sources}\\n".format(
        topic=topic, bullets="\\n".join(lines), sources="\\n".join(sources)
    )

    # 5) save
    date = datetime.date.today().isoformat()
    filename = f"brief_{date}.md"
    sv = requests.post(f"{BASE}/tools/save_markdown",
                       json={"filename": filename, "content": md}, headers=HEADERS, timeout=15)
    if sv.status_code != 200:
        print("Save error:", sv.text)
        sys.exit(1)
    print("Saved:", sv.json().get("path"))

if __name__ == "__main__":
    main()
