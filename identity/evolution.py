"""
identity/evolution.py
─────────────────────
The core of Ira's Identity Evolution System.
Slowly evolves Ira's personality and tracks long-term user behavior patterns.
"""

from datetime import datetime
from memory.store import save_memory

def evolve_identity(memory: dict, user_input: str, emotion_data: dict):
    """
    Gradually evolves Ira's identity traits based on interaction history.
    Maximum 1-2% change per call to ensure stability.
    """
    state = memory.setdefault("identity_state", {
        "confidence": 50, "assertiveness": 40, "warmth": 60,
        "humor_style": "playful", "communication_style": "concise",
        "evolution_points": 0
    })
    
    emotion = emotion_data.get("emotion", "neutral")
    bond = memory.get("ira_state", {}).get("bond_level", 50)
    
    # ── Trait Evolution ──
    # If user follows advice/success, confidence increases
    if emotion == "happy" or "thanks" in user_input.lower():
        state["confidence"] = min(100, state["confidence"] + 1)
        state["warmth"] = min(100, state["warmth"] + 1)
        
    # If user is repeatedly frustrated, assertiveness might adjust
    if emotion == "frustrated":
        if state["confidence"] > 70:
            state["assertiveness"] = min(100, state["assertiveness"] + 1) # Becomes more "take-charge"
        else:
            state["warmth"] = min(100, state["warmth"] + 1) # Becomes more "soothing"
            
    # Bond-based evolution
    if bond > 80:
        state["warmth"] = min(100, state["warmth"] + 1)
        state["communication_style"] = "expressive" if len(user_input.split()) > 10 else "concise"

    state["evolution_points"] += 1
    save_memory(memory)

def track_user_patterns(memory: dict, user_input: str):
    """
    Identifies long-term habits (e.g., late-night coding).
    """
    patterns = memory.setdefault("user_patterns", {
        "coding_hours": "unknown", "primary_topics": [], 
        "response_preference": "balanced", "frustration_triggers": []
    })
    
    now = datetime.now()
    hour = now.hour
    
    # Time Pattern
    if 23 <= hour or hour <= 4:
        patterns["coding_hours"] = "late_night"
        
    # Topic Tracking
    topics = ["flutter", "python", "ios", "swift", "api", "database", "ui"]
    input_lower = user_input.lower()
    for t in topics:
        if t in input_lower:
            if t not in patterns["primary_topics"]:
                patterns["primary_topics"].append(t)
                
    save_memory(memory)

def get_identity_profile(memory: dict) -> str:
    """
    Builds a descriptive string of Ira's current identity for the prompt.
    """
    ids = memory.get("identity_state", {})
    pats = memory.get("user_patterns", {})
    
    conf = ids.get("confidence", 50)
    warm = ids.get("warmth", 60)
    
    profile = []
    if conf > 75: profile.append("Very confident in suggestions.")
    elif conf < 30: profile.append("Slightly hesitant, asks for confirmation.")
    
    if warm > 75: profile.append("Deeply caring and supportive.")
    
    if pats.get("coding_hours") == "late_night":
        profile.append("Aware that user often works late nights.")
        
    if pats.get("primary_topics"):
        profile.append(f"Knows user works a lot with: {', '.join(pats['primary_topics'])}.")
        
    return " ".join(profile)
