"""
voice/processor.py
──────────────────
Handles the continuous listening loop and wake word logic.
"""

import time
from voice.ear import record_mic, transcribe_audio
from voice.tongue import speak_audio, stop_speaking
from personality.voice import speak_sys

from voice.wake import WakeState, detect_directed_speech, get_wake_response

# Global state
CURRENT_STATE = WakeState.IDLE
LAST_ACTIVE_TIME = 0
COOLDOWN_TIMEOUT = 15 # Seconds Ira stays "ready" without a wake word

def voice_loop(memory: dict):
    """
    Continuous voice interaction loop with Smart Wake.
    """
    global CURRENT_STATE, LAST_ACTIVE_TIME
    
    while True:
        # ── Step 1: Listen ──
        # duration 3s for idle, 5s for active
        duration = 5 if CURRENT_STATE == WakeState.ACTIVE else 3
        path = record_mic(duration=duration)
        if not path: continue
        
        text = transcribe_audio(path)
        if not text: continue
        
        # ── Step 2: Determine Activation ──
        current_time = time.time()
        is_follow_up = (CURRENT_STATE != WakeState.IDLE and (current_time - LAST_ACTIVE_TIME < COOLDOWN_TIMEOUT))
        
        if is_follow_up:
            # We are already in a convo — proceed normally
            directed = {"is_directed": True, "confidence": 1.0}
        else:
            # Check if this new speech is directed at us
            directed = detect_directed_speech(text, memory)
            
        if not directed["is_directed"] or directed.get("confidence", 0) < 0.6:
            # Not talking to us — stay/return to idle
            if not is_follow_up: 
                CURRENT_STATE = WakeState.IDLE
                continue
            else:
                # If we were active but user said something unrelated, eventually timeout
                if current_time - LAST_ACTIVE_TIME > COOLDOWN_TIMEOUT:
                    CURRENT_STATE = WakeState.IDLE
                continue

        # ── Step 3: Respond to Wake ──
        if CURRENT_STATE == WakeState.IDLE:
            wake_msg = get_wake_response(memory)
            speak_audio(wake_msg)
            # If the user only said "Ira" or "Sun zara", we wait for the actual command
            if len(text.split()) < 3: 
                CURRENT_STATE = WakeState.ACTIVE
                LAST_ACTIVE_TIME = time.time()
                continue

        # ── Step 4: Process Command ──
        CURRENT_STATE = WakeState.ACTIVE
        LAST_ACTIVE_TIME = time.time()
        return text # Pass back to main.py loop
