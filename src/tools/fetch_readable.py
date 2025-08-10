import requests
from bs4 import BeautifulSoup
import trafilatura

# Friendlier, browser-like headers reduce 403s from some sites
BROWSER_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
}

def fetch_readable(url: str):
    if not url.startswith("http://") and not url.startswith("https://"):
        raise ValueError("URL must start with http:// or https://")

    try:
        r = requests.get(url, timeout=15, headers=BROWSER_HEADERS, allow_redirects=True)
        r.raise_for_status()
    except requests.HTTPError as e:
        # Common paywall/blocked statuses
        if r.status_code in (401, 402, 403, 451):
            raise ValueError(f"Access blocked by site ({r.status_code}). Try another source.")
        raise ValueError(f"HTTP error fetching URL ({r.status_code}).")
    except requests.RequestException as e:
        raise ValueError(f"Network error fetching URL: {e}")

    if len(r.content) > 2_000_000:
        raise ValueError("Response too large (>2 MB)")

    html = r.text

    # Use trafilatura for clean text where possible
    text = (trafilatura.extract(html) or "").strip()

    soup = BeautifulSoup(html, "html.parser")
    page_title = (soup.title.string.strip() if soup.title and soup.title.string else url)

    # Fallback if trafilatura yields too little
    if len(text) < 50:
        for s in soup(["script", "style", "noscript"]):
            s.decompose()
        text = " ".join(soup.stripped_strings).strip()

    if len(text) < 50:
        raise ValueError("Readable text too short; try a different URL")

    return {"url": url, "title": page_title, "text": text}
