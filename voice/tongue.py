"""
voice/tongue.py
───────────────
The speech output system (TTS).
Uses Mac's built-in 'say' command for extreme speed or Piper (if installed).
Integrates with Presence and Emotion layers.
"""

import subprocess
import os
import time

def speak_audio(text: str, emotion_hint: str = "neutral"):
    """
    Converts text to speech and plays it.
    Adjusts rate and style based on emotion.
    """
    if not text:
        return

    # ── Emotion Awareness ──
    # Map emotions to 'say' command parameters
    rate = 175 # default
    voice = "Ava" # High quality Siri-like voice on Mac
    
    if emotion_hint == "excited":
        rate = 200
    elif emotion_hint == "tired":
        rate = 140
    elif emotion_hint == "frustrated":
        rate = 160
    elif emotion_hint == "caring":
        rate = 155
        voice = "Ava"

    # ── Presence Integration ──
    # (Handling text style before TTS is called)
    
    # ── Command Execution ──
    # Using 'say' as it's built-in and very responsive on Mac.
    # To use Piper: replace this with piper binary call.
    try:
        # -v specifies voice, -r specifies rate (words per minute)
        subprocess.Popen(["say", "-v", voice, "-r", str(rate), text])
    except Exception as e:
        print(f"[TTS Error] {e}")

def stop_speaking():
    """Interrupts any current speech."""
    subprocess.run(["killall", "say"], capture_output=True)
