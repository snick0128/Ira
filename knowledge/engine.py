"""
knowledge/engine.py
───────────────────
Local knowledge system.
Topics are summarised by Ollama and stored as plain text files.
Retrieval uses keyword matching + AI ranking — no external vector DB needed.
"""

import os
import json
import glob
from datetime import datetime

from brain.ollama_client import generate_response, _call_ollama
from personality.voice import speak_sys, speak_success, speak_error

KNOWLEDGE_DIR = os.path.join(os.path.dirname(__file__), "..", "knowledge", "topics")
INDEX_FILE    = os.path.join(os.path.dirname(__file__), "..", "knowledge", "index.json")


def _ensure_dirs() -> None:
    os.makedirs(KNOWLEDGE_DIR, exist_ok=True)


def _load_index() -> dict:
    if os.path.exists(INDEX_FILE):
        try:
            with open(INDEX_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def _save_index(index: dict) -> None:
    with open(INDEX_FILE, "w", encoding="utf-8") as f:
        json.dump(index, f, indent=2, ensure_ascii=False)


def _topic_filename(topic: str) -> str:
    safe = topic.lower().replace(" ", "_").replace("/", "-")[:60]
    return os.path.join(KNOWLEDGE_DIR, f"{safe}.txt")


# ─── Public API ───────────────────────────────────────────────────────────────

from typing import Optional

def learn_topic(topic: str, memory: Optional[dict] = None) -> str:
    """
    Performs full R&D on a topic:
    1. Web Search
    2. Multi-source collection
    3. AI Summarization
    4. Persistent storage
    """
    from knowledge.research import collect_research_data, clean_research
    
    _ensure_dirs()
    index = _load_index()

    speak_sys(f"'{topic}' ke baare mein R&D kar rahi hoon... 🔍")
    
    # ── Step 1 & 2: Collect & Clean Data ─────────────────────────────
    raw_data = collect_research_data(topic)
    if not raw_data:
        speak_sys("Web resources nahi mile, general knowledge use kar rahi hoon.")
        raw_data = f"General query for {topic}"
    
    cleaned_data = clean_research(raw_data)
    user_role = (memory or {}).get("role", "developer")

    # ── Step 3: AI Summarization ──────────────────────────────────────
    prompt = f"""
You are an expert R&D assistant. Summarize the following multi-source research into a highly practical technical guide.

Topic: {topic}
User Role: {user_role}

Research Data:
\"\"\"
{cleaned_data}
\"\"\"

INSTRUCTIONS:
- Break it into: Overview, Core Concepts, Practical Examples, Best Practices.
- Use a clean markdown structure.
- Focus on what's actually useful for a {user_role}.
- Keep it concise but detailed enough to be used as a reference.
"""
    summary = generate_response(prompt)

    # ── Step 4: Storage ───────────────────────────────────────────────
    fpath = _topic_filename(topic)
    with open(fpath, "w", encoding="utf-8") as f:
        f.write(f"# {topic}\nResearch Date: {datetime.now().isoformat()}\n\n{summary}\n")

    # Update index
    index[topic.lower()] = {
        "file": fpath,
        "learned_at": datetime.now().isoformat(),
        "snippet": summary[:120],
    }
    _save_index(index)

    speak_success(f"'{topic}' seekh liya aur store kar diya! 📚")
    return summary


def retrieve_knowledge(query: str) -> str:
    """
    Find relevant stored knowledge for a query.
    Uses keyword scan first, then AI ranking if multiple matches.
    Returns formatted string or empty string if nothing found.
    """
    _ensure_dirs()
    index = _load_index()

    if not index:
        return ""

    query_lower = query.lower()

    # ── Step 1: keyword match on index keys ───────────────────────────────
    candidates = []
    for topic_key, meta in index.items():
        if any(word in topic_key for word in query_lower.split()):
            fpath = meta.get("file", "")
            if os.path.exists(fpath):
                with open(fpath, "r", encoding="utf-8") as f:
                    candidates.append((topic_key, f.read()))

    if not candidates:
        return ""

    if len(candidates) == 1:
        return candidates[0][1]

    # ── Step 2: AI picks the most relevant if multiple matches ─────────────
    topics_list = "\n".join(f"{i+1}. {t}" for i, (t, _) in enumerate(candidates))
    pick_prompt = f"""
User asked: "{query}"
Available knowledge topics:
{topics_list}

Which topic number is most relevant? Reply with ONLY the number.
"""
    pick = _call_ollama(pick_prompt, stream=False).strip()
    try:
        idx = int(pick.split()[0]) - 1
        return candidates[idx][1]
    except (ValueError, IndexError):
        return candidates[0][1]


def list_topics() -> list[str]:
    """Return all learned topic names."""
    return list(_load_index().keys())
