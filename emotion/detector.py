"""
emotion/detector.py
──────────────────
Uses Ollama to detect user's emotional tone based on input and context.
"""

import json
from brain.ollama_client import _call_ollama
from memory.store import get_recent_history

def detect_emotion(user_input: str, memory: dict) -> dict:
    """
    Detects emotion and intent, considering emotional history.
    """
    history = get_recent_history(memory, turns=5)
    patterns = memory.get("emotional_history", [])
    
    prompt = f"""
Analyze the user's emotional state and intent.

User Input: "{user_input}"
Recent History: {history}
Recent Emotional Patterns: {patterns}

Instructions:
1. Identify Emotion: happy, neutral, frustrated, confused, excited, tired.
2. Identify Intent: asking for help, social chat, complaining, expressing success, trying to learn.
3. Check for Patterns: Does the user look repeatedly frustrated with the same thing?

Return ONLY valid JSON:
{{
  "emotion": "<emotion>",
  "intent": "<intent>",
  "pattern_detected": <true|false>,
  "confidence": <0.0-1.0>,
  "suggested_topic": "<short topic name for memory>"
}}
"""
    raw = _call_ollama(prompt, stream=False).strip().strip("```json").strip("```").strip()
    try:
        return json.loads(raw)
    except:
        return {"emotion": "neutral", "intent": "chat", "confidence": 0.5}
