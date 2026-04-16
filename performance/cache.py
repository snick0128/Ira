"""
performance/cache.py
────────────────────
Simple memory-based response caching for repeated queries.
"""

_cache = {}

def get_cached_response(prompt: str) -> str | None:
    return _cache.get(prompt)

def cache_response(prompt: str, response: str):
    # Keep cache small
    if len(_cache) > 100:
        _cache.clear()
    _cache[prompt] = response
