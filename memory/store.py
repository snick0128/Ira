"""
memory/store.py
───────────────
Persistent memory for Ira.
Stores user profile, preferences, and conversation history in memory.json.
"""

import json
import os
import copy
from datetime import datetime
from typing import Any

MEMORY_FILE = os.path.join(os.path.dirname(__file__), "..", "memory.json")
SESSION_CONTEXT: list[dict[str, Any]] = []
MAX_SESSION_CONTEXT_ENTRIES = 20
SESSION_SUMMARY_ENTRIES = 8

DEFAULT_MEMORY = {
    "name": "",
    "nickname": "",
    "role": "",
    "goal": "",
    "preferences": {},
    "topics_learned": [],
    "history": [],
    "emotional_history": [],
    "ira_state": {
        "mood": "calm",
        "mood_intensity": 0.2,
        "bond_level": 50,
        "last_interaction": ""
    },
    "identity_state": {
        "confidence": 50,
        "assertiveness": 40,
        "warmth": 60,
        "humor_style": "playful",
        "communication_style": "concise",
        "evolution_points": 0
    },
    "user_patterns": {
        "coding_hours": "unknown",
        "primary_topics": [],
        "response_preference": "balanced",
        "frustration_triggers": []
    }
}

def _deep_merge(defaults: dict, overrides: dict) -> dict:
    """
    Recursively merge two dicts, preserving defaults for missing nested keys.
    """
    merged: dict[str, Any] = {}

    for key, default_value in defaults.items():
        override_value = overrides.get(key)
        if isinstance(default_value, dict):
            if isinstance(override_value, dict):
                merged[key] = _deep_merge(default_value, override_value)
            else:
                merged[key] = _deep_merge(default_value, {})
        else:
            merged[key] = copy.deepcopy(override_value) if key in overrides else copy.deepcopy(default_value)

    for key, value in overrides.items():
        if key not in merged:
            merged[key] = copy.deepcopy(value)

    return merged


def _new_default_memory() -> dict:
    """Return a fresh memory object (no shared nested references)."""
    return _deep_merge(DEFAULT_MEMORY, {})


def load_memory() -> dict:
    """Load memory from disk. Returns default if file missing or corrupt."""
    path = os.path.abspath(MEMORY_FILE)
    if not os.path.exists(path):
        return _new_default_memory()
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return _new_default_memory()
        # Merge with defaults so nested new keys are always present
        return _deep_merge(DEFAULT_MEMORY, data)
    except (json.JSONDecodeError, IOError):
        return _new_default_memory()


def save_memory(memory: dict) -> None:
    """Persist memory dict to disk."""
    path = os.path.abspath(MEMORY_FILE)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(memory, f, indent=2, ensure_ascii=False)


def update_memory(memory: dict, updates: dict) -> dict:
    """
    Merge updates into memory dict and save.
    Handles nested keys like preferences gracefully.
    """
    for key, value in updates.items():
        if key == "preferences" and isinstance(value, dict):
            memory.setdefault("preferences", {}).update(value)
        elif key == "history":
            # history is appended, not replaced
            memory.setdefault("history", []).extend(
                value if isinstance(value, list) else [value]
            )
        elif key == "topics_learned":
            existing = set(memory.get("topics_learned", []))
            new_topics = value if isinstance(value, list) else [value]
            memory["topics_learned"] = list(existing | set(new_topics))
        else:
            memory[key] = value

    save_memory(memory)
    return memory


def add_session_context(role: str, message: str, emotion: str = "neutral") -> None:
    """
    Add an interaction to the in-memory session context.
    Keeps only the last MAX_SESSION_CONTEXT_ENTRIES records.
    """
    clean_message = (message or "").strip()
    if not clean_message:
        return

    normalized_role = role.lower().strip() if isinstance(role, str) else "unknown"
    entry = {
        "role": normalized_role,
        "message": clean_message,
        "emotion": (emotion or "neutral").lower(),
        "timestamp": datetime.now().isoformat(),
    }
    SESSION_CONTEXT.append(entry)

    if len(SESSION_CONTEXT) > MAX_SESSION_CONTEXT_ENTRIES:
        del SESSION_CONTEXT[:-MAX_SESSION_CONTEXT_ENTRIES]


def _format_session_time(iso_ts: str) -> str:
    try:
        return datetime.fromisoformat(iso_ts).strftime("%H:%M")
    except Exception:
        return "??:??"


def get_session_summary() -> str:
    """
    Return a compact session summary using the latest interactions.
    Format example: [13:30] User (happy): message...
    """
    if not SESSION_CONTEXT:
        return ""

    lines: list[str] = []
    for entry in SESSION_CONTEXT[-SESSION_SUMMARY_ENTRIES:]:
        role = entry.get("role", "user")
        role_label = "User" if role == "user" else "Ira" if role == "ira" else role.title()
        emotion = entry.get("emotion", "neutral")
        message = " ".join(entry.get("message", "").split())
        if len(message) > 180:
            message = f"{message[:177]}..."
        lines.append(f"[{_format_session_time(entry.get('timestamp', ''))}] {role_label} ({emotion}): {message}")

    return "\n".join(lines)


def add_to_history(memory: dict, role: str, message: str) -> dict:
    """
    Append a conversation turn to history.
    role: 'user' or 'ira'
    """
    entry = {
        "role": role,
        "message": message,
        "timestamp": datetime.now().isoformat(),
    }
    memory.setdefault("history", []).append(entry)

    # Keep only last 50 turns to avoid bloat
    if len(memory["history"]) > 50:
        memory["history"] = memory["history"][-50:]

    save_memory(memory)
    return memory


def get_recent_history(memory: dict, turns: int = 6) -> str:
    """Return last N turns formatted as a conversation string."""
    history = memory.get("history", [])[-turns:]
    lines = []
    for entry in history:
        speaker = "You" if entry["role"] == "user" else "Ira"
        lines.append(f"{speaker}: {entry['message']}")
    return "\n".join(lines)


def is_new_user(memory: dict) -> bool:
    """Returns True if user hasn't been onboarded yet."""
    return not bool(memory.get("name", "").strip())
