"""
knowledge/research.py
─────────────────────
Local research engine for Ira.
Searches the web (DuckDuckGo), collects multiple sources, and aggregates data.
"""

import requests
import re
from typing import List

def search_ddg(query: str, max_results: int = 5) -> List[dict]:
    """
    Perform a web search using DuckDuckGo's HTML version (no API required).
    Returns list of {title, snippet, link}.
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    url = f"https://html.duckduckgo.com/html/?q={query.replace(' ', '+')}"
    
    try:
        resp = requests.get(url, headers=headers, timeout=10)
        resp.raise_for_status()
        
        # Simple regex-based parsing of the DDG HTML
        # Extracting result links and snippets
        results = []
        body = resp.text
        
        # Find result containers
        # DDG HTML result structure is roughly: <div class="result__body">...</div>
        matches = re.findall(r'<div class="result__body">(.*?)</div>', body, re.DOTALL)
        
        for match in matches[:max_results]:
            # Extract Title and Link
            title_match = re.search(r'<a class="result__a" href="(.*?)">(.*?)</a>', match, re.DOTALL)
            snippet_match = re.search(r'<a class="result__snippet" href=".*?">(.*?)</a>', match, re.DOTALL)
            
            if title_match:
                link = title_match.group(1)
                # Clean up title
                title = re.sub(r'<.*?>', '', title_match.group(2)).strip()
                snippet = re.sub(r'<.*?>', '', snippet_match.group(1)).strip() if snippet_match else ""
                
                # Unescape some common HTML entities
                title = title.replace("&amp;", "&").replace("&quot;", "\"")
                snippet = snippet.replace("&amp;", "&").replace("&quot;", "\"")
                
                results.append({"title": title, "snippet": snippet, "link": link})
        
        return results
    except Exception as e:
        print(f"[Research Error] Search failed: {e}")
        return []

def collect_research_data(topic: str) -> str:
    """
    Collects raw research text from multiple sources.
    """
    results = search_ddg(topic)
    if not results:
        return ""
        
    compiled_text = [f"Topic: {topic}\n"]
    for i, res in enumerate(results, 1):
        compiled_text.append(f"Source {i}: {res['title']}\nURL: {res['link']}\nSnippet: {res['snippet']}\n")
        
    return "\n".join(compiled_text)

def clean_research(text: str) -> str:
    """
    Basic text cleaning to remove extra noise.
    """
    text = re.sub(r'\s+', ' ', text) # collapse whitespace
    return text.strip()
