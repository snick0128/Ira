"""
main.py
───────
The main entry point for Ira.
Orchestrates memory, onboarding, planning, and execution.
"""

import sys
import os

# Add current directory to path so imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from personality.voice import banner, speak, ask, divider, speak_sys, speak_success
from memory.store import load_memory, add_to_history, is_new_user, add_session_context
from brain.onboarding import run_onboarding
from agent.planner import decide
from agent.executor import execute_plan

def main():
    banner()
    
    # ── Load Memory ──
    memory = load_memory()
    
    # ── Self-Initialization (Onboarding) ──
    from brain.ollama_client import warm_up_model
    warm_up_model()

    if is_new_user(memory):
        memory = run_onboarding()
    else:
        nickname = memory.get("nickname", memory.get("name", "Dost"))
        speak(f"Welcome back, {nickname}! 👋")

    # ── Main Loop ──
    import time
    from emotion.detector import detect_emotion
    from emotion.state import update_ira_state, update_bond
    from emotion.personality import apply_personality_drift, record_emotional_pattern
    from presence.rhythm import decide_presence, apply_delay
    from performance.reaction import trigger_instant_reaction
    
    last_input_time = time.time()
    input_buffer = []

    # ── Voice Mode Setup ──
    VOICE_MODE = "--voice" in sys.argv
    if VOICE_MODE:
        from voice.processor import voice_loop, stop_speaking
        from voice.tongue import speak_audio
        speak_sys("Smart Wake Mode ON. I'm listening...")

    while True:
        # ── Autonomy Layer ──
        from autonomy.loop import run_autonomy_check
        run_autonomy_check(memory, voice_mode=VOICE_MODE)

        if VOICE_MODE:
            user_input = voice_loop(memory)
        else:
            user_input = ask("Ira")
        
        if not user_input: continue

        # ── Instant Reaction (Fillers) ──
        trigger_instant_reaction(VOICE_MODE)

        current_time = time.time()
        
        # ── Attention / Merge Logic ──
        if current_time - last_input_time < 2.0:
            input_buffer.append(user_input)
            last_input_time = current_time
            if len(input_buffer) < 3: 
                continue 
        
        if input_buffer:
            input_buffer.append(user_input)
            user_input = " ".join(input_buffer)
            input_buffer = []

        last_input_time = current_time

        # ── Emotion, Personality & Identity Layer ──
        from identity.evolution import evolve_identity, track_user_patterns
        emotion_data = detect_emotion(user_input, memory)
        user_emotion = emotion_data.get("emotion", "neutral")
        memory["_last_emotion"] = user_emotion
        
        update_ira_state(memory, user_emotion, emotion_data.get("confidence", 0.5))
        update_bond(memory, user_input)
        apply_personality_drift(memory, user_input, user_emotion)
        evolve_identity(memory, user_input, emotion_data)
        track_user_patterns(memory, user_input)
        
        if emotion_data.get("suggested_topic"):
            record_emotional_pattern(memory, emotion_data["suggested_topic"], user_emotion)
            
        # ── Presence Layer ──
        presence = decide_presence(user_input, memory, emotion_data)
        
        if presence["response_type"] == "silent":
            continue
            
        if presence["response_type"] == "short":
            apply_delay(presence["delay_ms"])
            if VOICE_MODE: speak_audio(presence["micro_text"], user_emotion)
            speak(presence["micro_text"])
            add_to_history(memory, "user", user_input)
            add_to_history(memory, "ira", presence["micro_text"])
            add_session_context("user", user_input, user_emotion)
            add_session_context("ira", presence["micro_text"], memory.get("ira_state", {}).get("mood", "calm"))
            continue

        apply_delay(presence["delay_ms"])
        add_to_history(memory, "user", user_input)
        add_session_context("user", user_input, user_emotion)
        
        # ── AI Decision Layer ──
        decision = decide(user_input, memory)
        
        if decision["mode"] == "action":
            response = execute_plan(decision["plan"], memory, user_input)
            if VOICE_MODE: 
                speak_audio(response, user_emotion)
            speak(response)
        else:
            # Mode 'chat' already streamed the result in decide()
            response = decision["response"]
            if VOICE_MODE:
                speak_audio(response, user_emotion)
            
        add_to_history(memory, "ira", response)
        add_session_context("ira", response, memory.get("ira_state", {}).get("mood", "calm"))

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n")
        speak("Allah hafiz! (Keyboard Interrupt block)")
        sys.exit(0)
    except Exception as e:
        speak(f"Arre kuch gadbad ho gayi: {e}")
        import traceback
        traceback.print_exc()
