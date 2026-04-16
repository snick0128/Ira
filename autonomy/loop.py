"""
autonomy/loop.py
────────────────
Periodically checks the initiative engine and triggers actions.
"""

import time
from datetime import datetime
from autonomy.initiative import decide_proactivity
from personality.voice import speak, speak_sys
from voice.tongue import speak_audio

# Global state to prevent spam
LAST_PROACTIVE_TIME = 0.0
PROACTIVE_COOLDOWN = 300  # 5 minutes minimum between proactive nudges


def _is_quiet_hours(now: datetime) -> bool:
    return 1 <= now.hour < 6


def _tone_message_for_mood(message: str, mood: str) -> str:
    if not message:
        return message
    prefix_map = {
        "protective": "Sun, dhyan se —",
        "concerned": "Ek sec,",
        "relieved": "Accha,",
        "warm": "Yaar,",
        "excited": "OMG,",
        "gentle": "Softly bolu to,",
    }
    prefix = prefix_map.get((mood or "").lower())
    if not prefix:
        return message
    return f"{prefix} {message}"

def run_autonomy_check(memory: dict, voice_mode: bool = False):
    """
    Periodic check called from the main loop.
    """
    global LAST_PROACTIVE_TIME

    now = datetime.now()
    current_time = time.time()
    if current_time - LAST_PROACTIVE_TIME < PROACTIVE_COOLDOWN:
        return

    last_emotion = memory.get("_last_emotion", "neutral")
    if last_emotion in ("frustrated", "confused"):
        return

    ira_state = memory.get("ira_state", {})
    bond_level = ira_state.get("bond_level", 50)
    if bond_level < 30:
        return

    if _is_quiet_hours(now):
        return

    # Consultation
    decision = decide_proactivity(memory)
    if not isinstance(decision, dict):
        return
    if decision.get("type") == "ignore":
        return

    LAST_PROACTIVE_TIME = current_time
    mood = ira_state.get("mood", "calm")

    if decision.get("type") == "suggest":
        raw_msg = decision.get("message", "")
        msg = _tone_message_for_mood(raw_msg, mood)
        speak_sys(f"Proactive shift: {decision.get('reason', 'no reason')}")
        if voice_mode and msg:
            speak_audio(msg, mood)
        if msg:
            speak(msg)

    elif decision.get("type") == "execute":
        speak_sys(f"Self-starting: {decision.get('action', 'unspecified action')}")
        execute_msg = decision.get("message") or "Maine ek proactive action evaluate kiya."
        execute_msg = _tone_message_for_mood(execute_msg, mood)
        if voice_mode and execute_msg:
            speak_audio(execute_msg, mood)
        if execute_msg:
            speak(execute_msg)
