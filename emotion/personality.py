"""
emotion/personality.py
──────────────────────
Manages Ira's personality drift and long-term behavioral evolution.
"""

import random
from memory.store import save_memory

def apply_personality_drift(memory: dict, user_input: str, user_emotion: str):
    """
    Adjusts Ira's personality traits based on interaction style.
    """
    p_state = memory.setdefault("personality_state", {
        "humor_level": 50,
        "formality": 40,
        "playfulness": 50,
        "interaction_count": 0
    })
    
    p_state["interaction_count"] += 1
    input_lower = user_input.lower()
    
    # ── Humor & Playfulness Drift ──
    # If user uses emojis or slang, increase playfulness
    if any(e in user_input for e in ["😂", "🤣", "lol", "lmao", "haha", "mast", "maza"]):
        p_state["playfulness"] = min(100, p_state["playfulness"] + 2)
        p_state["humor_level"] = min(100, p_state["humor_level"] + 1)
    
    # ── Formality Drift ──
    # If user uses formal English or complex technical queries, increase formality
    if len(user_input.split()) > 10 and "?" in user_input and user_emotion == "neutral":
        p_state["formality"] = min(100, p_state["formality"] + 2)
    elif any(word in input_lower for word in ["bhai", "yaar", "bro", "dost"]):
        p_state["formality"] = max(0, p_state["formality"] - 3)
        p_state["playfulness"] = min(100, p_state["playfulness"] + 1)
        
    # ── Slight Random Drift (Realism) ──
    if p_state["interaction_count"] % 5 == 0:
        trait = random.choice(["humor_level", "formality", "playfulness"])
        p_state[trait] += random.choice([-1, 1])
        p_state[trait] = max(0, min(100, p_state[trait]))

    save_memory(memory)

def record_emotional_pattern(memory: dict, topic: str, emotion: str):
    """
    Stores emotional patterns for contextual recall.
    """
    history = memory.setdefault("emotional_history", [])
    
    # Clean topic (keep it short)
    topic = topic.lower().strip()[:30]
    
    # Update existing topic or add new
    found = False
    for entry in history:
        if entry["topic"] == topic:
            entry["emotion"] = emotion
            entry["count"] = entry.get("count", 0) + 1
            found = True
            break
    
    if not found:
        history.append({"topic": topic, "emotion": emotion, "count": 1})
        
    # Keep last 20 patterns
    if len(history) > 20:
        history.pop(0)
        
    save_memory(memory)

def get_style_hint(memory: dict) -> str:
    """
    Returns a brief style instruction based on persona state.
    """
    p = memory.get("personality_state", {})
    bond = memory.get("ira_state", {}).get("bond_level", 50)
    
    hints = []
    if bond > 70:
        hints.append("High Bond: Be very casual, use 'tu'/'tera' instead of 'aap', tease him a bit.")
    elif bond < 30:
        hints.append("Low Bond: Be polite and respectful, try to be helpful to win trust.")
        
    if p.get("playfulness", 50) > 70:
        hints.append("Playful: Use more emojis, lighthearted jokes.")
    if p.get("formality", 40) > 60:
        hints.append("Formal: Use clear English more than Hinglish.")
    else:
        hints.append("Casual: Stick to natural Hinglish slang.")
        
    return " ".join(hints)
