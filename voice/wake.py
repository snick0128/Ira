"""
voice/wake.py
─────────────
Smart Wake System for Ira.
Handles explicit, natural, and contextual activation using intent analysis.
"""
import re

WAKE_KEYWORDS = [
    "ira",
    "hey ira",
    "sun zara",
    "sun",
    "ek kaam kar",
    "zara ye dekh",
    "help kar",
    "listen",
    "yo ira",
    "bata",
]

IGNORE_PATTERNS = [
    "ira is",
    "ira was",
    "ira means",
    "name is ira",
]

class WakeState:
    IDLE = "idle"         # Low-power listening
    ACTIVE = "active"     # Currently speaking or just finished
    COOLDOWN = "cooldown" # Recently active, ready for follow-up

def detect_directed_speech(text: str, memory: dict) -> dict:
    """
    Instant wake detection without LLM calls.
    - IGNORE pattern => not directed
    - WAKE keyword match => directed with high confidence
    - otherwise => not directed
    """
    _ = memory  # preserved for interface compatibility
    normalized = " ".join((text or "").lower().split())
    if not normalized:
        return {"is_directed": False, "confidence": 0.0, "intent": "irrelevant"}

    if any(pattern in normalized for pattern in IGNORE_PATTERNS):
        return {"is_directed": False, "confidence": 0.0, "intent": "irrelevant"}

    for keyword in WAKE_KEYWORDS:
        if " " in keyword:
            if keyword in normalized:
                return {"is_directed": True, "confidence": 0.95, "intent": "command"}
            continue
        if re.search(rf"\b{re.escape(keyword)}\b", normalized):
            return {"is_directed": True, "confidence": 0.95, "intent": "command"}

    return {"is_directed": False, "confidence": 0.0, "intent": "irrelevant"}

def get_wake_response(memory: dict) -> str:
    """
    Returns a natural response to being woken up based on bond level.
    """
    bond = memory.get("ira_state", {}).get("bond_level", 50)
    
    if bond > 80:
        return random_pick(["bol na", "kya scene hai", "hmm bata", "sun rahi hoon"])
    elif bond > 40:
        return random_pick(["haan bolo?", "yes?", "ji?", "kya hua?"])
    else:
        return random_pick(["Yes, I am listening.", "How can I help?", "Ji, kahiye?"])

def random_pick(options):
    import random
    return random.choice(options)
