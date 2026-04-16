"""
emotion/state.py
───────────────
Manages Ira's internal emotional state and bond levels.
"""

from datetime import datetime
from memory.store import save_memory
DEFAULT_MOOD = "calm"
DEFAULT_MOOD_INTENSITY = 0.2

MOOD_TRANSITIONS = {
    ("calm", "happy"): "warm",
    ("calm", "frustrated"): "concerned",
    ("warm", "frustrated"): "protective",
    ("concerned", "happy"): "relieved",
    ("warm", "excited"): "excited",
    ("excited", "tired"): "gentle",
}


def _ensure_ira_state(memory: dict) -> dict:
    state = memory.setdefault("ira_state", {})
    state.setdefault("mood", DEFAULT_MOOD)
    state.setdefault("mood_intensity", DEFAULT_MOOD_INTENSITY)
    state.setdefault("bond_level", 50)
    state.setdefault("last_interaction", datetime.now().isoformat())
    return state


def _normalize_confidence(confidence: float) -> float:
    try:
        value = float(confidence)
    except (TypeError, ValueError):
        value = 0.5
    return max(0.0, min(1.0, value))


def update_ira_state(memory: dict, user_emotion: str, confidence: float) -> dict:
    """
    Updates Ira's internal emotional state while preserving continuity.
    """
    state = _ensure_ira_state(memory)
    current_mood = state.get("mood", DEFAULT_MOOD)
    current_intensity = float(state.get("mood_intensity", DEFAULT_MOOD_INTENSITY))
    normalized_conf = _normalize_confidence(confidence)
    emotion = (user_emotion or "").lower().strip()

    next_mood = MOOD_TRANSITIONS.get((current_mood, emotion), current_mood)
    state["mood"] = next_mood

    # Intensity evolves gradually (never resets abruptly).
    transition_boost = 0.18 if next_mood != current_mood else 0.04
    state["mood_intensity"] = round(
        max(0.05, min(1.0, (current_intensity * 0.82) + (normalized_conf * transition_boost))),
        3,
    )
    state["last_interaction"] = datetime.now().isoformat()
    memory["_ira_inner_state"] = f"Ira is currently feeling {state['mood']}"
    save_memory(memory)
    return state

def update_bond(memory: dict, user_input: str) -> int:
    """
    Increases or decreases bond level based on user feedback.
    """
    state = _ensure_ira_state(memory)
    input_lower = user_input.lower()
    
    positive_words = ["nice", "good", "thanks", "dhanyawad", "shukriya", "mazza", "great", "love", "wow", "helpful"]
    negative_words = ["bad", "useless", "stupid", "bakwas", "bekar", "hate", "dumb"]
    
    if any(word in input_lower for word in positive_words):
        state["bond_level"] = min(100, state["bond_level"] + 2)
    elif any(word in input_lower for word in negative_words):
        state["bond_level"] = max(0, state["bond_level"] - 5)
    save_memory(memory)
    return state["bond_level"]
