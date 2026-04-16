"""
performance/reaction.py
───────────────────────
Instant reaction fillers to mask LLM latency.
Provides sub-50ms feedback.
"""

import random
from personality.voice import speak
from voice.tongue import speak_audio

FILLERS = [
    "haan bol...", 
    "hmm...", 
    "ek sec...", 
    "acha...", 
    "theek hai...",
    "sun rahi hoon...",
    "acha sun..."
]

def get_instant_filler() -> str:
    """Returns a random natural filler."""
    return random.choice(FILLERS)

def trigger_instant_reaction(voice_mode: bool = False, emotion: str = "neutral"):
    """
    Called immediately after user input.
    """
    filler = get_instant_filler()
    if voice_mode:
        speak_audio(filler, emotion)
    speak(filler)
