"""
awareness/self.py
─────────────────
Detection and handling of self-references.
Allows Ira to know when the user is talking about her or building her.
"""

from brain.ollama_client import _call_ollama
import json

def detect_self_reference(text: str, memory: dict) -> dict:
    """
    Analyzes if the user is talking about Ira, the system, or the project.
    """
    history = memory.get("history", [])
    last_subject = memory.get("_last_subject", "external")
    
    prompt = f"""
Analyze if common pronouns (you, this, it) or nouns (project, system, AI, Ira) refer to the AI itself.

User said: "{text}"
Recent context: {history[-1]['message'] if history else "None"}

Rules:
- Subject = "ira_self" if talking about Ira's personality, code, emotion, project status, or direct "you".
- Subject = "external" if talking about coding tasks, news, or general topics.

Return JSON ONLY:
{{
  "is_self_reference": true/false,
  "confidence": 0.0-1.0,
  "type": "direct | indirect",
  "subject": "ira_self | external"
}}
"""
    try:
        raw = _call_ollama(prompt, stream=False).strip().strip("```json").strip("```").strip()
        data = json.loads(raw)
        return data
    except:
        return {"is_self_reference": False, "confidence": 0.0, "subject": "external"}

def update_subject_context(memory: dict, awareness_data: dict):
    """Stores the last subject for context linking."""
    memory["_last_subject"] = awareness_data.get("subject", "external")
