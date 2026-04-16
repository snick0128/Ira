"""
presence/rhythm.py
──────────────────
Manages conversation flow, timing, and intentional silence.
"""

import time
import random

def decide_presence(user_input: str, memory: dict, emotion_data: dict) -> dict:
    """
    Decides how Ira should technically present her response.
    Returns: {
      "response_type": "full" | "short" | "silent" | "delayed",
      "delay_ms": int,
      "micro_text": Optional[str]
    }
    """
    history = memory.get("history", [])
    bond = memory.get("ira_state", {}).get("bond_level", 50)
    user_emotion = emotion_data.get("emotion", "neutral")
    input_len = len(user_input.split())
    
    # ── Timing & Delay Logic ──
    delay = random.randint(300, 800) # Base delay
    
    if input_len > 20: # Long message needs "thought"
        delay += random.randint(1000, 2000)
    if user_emotion in ["frustrated", "tired"]:
        delay += 500 # Empathetic pause
        
    # ── Silence & Micro-Reaction Logic ──
    # If the user just says "hmm", "theek है", "ok", or just a filler
    fillers = ["hmm", "ok", "theek", "acha", "han", "k", "cool"]
    if user_input.lower().strip() in fillers:
        if random.random() < 0.4: # 40% chance of silence
            return {"response_type": "silent", "delay_ms": 0, "micro_text": None}
        return {
            "response_type": "short",
            "delay_ms": 500,
            "micro_text": random.choice(["hmm...", "acha...", "got it", "theek hai..."])
        }

    # If it's pure social chat with high bond, sometimes just a small react
    if bond > 80 and user_emotion == "happy" and random.random() < 0.2:
        return {
            "response_type": "short",
            "delay_ms": 300,
            "micro_text": random.choice(["Nice!", "Mast 😄", "Arre waah!"])
        }

    # Default is normal planned response
    return {"response_type": "full", "delay_ms": delay, "micro_text": None}

def apply_delay(delay_ms: int):
    """Simulates AI presence by waiting."""
    if delay_ms > 0:
        time.sleep(delay_ms / 1000.0)
