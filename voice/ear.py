"""
voice/ear.py
────────────
The speech recognition system (STT).
Uses 'whisper.cpp' (tiny/base model) for local transcription.
"""

import subprocess
import os

WHISPER_BIN = "whisper-cpp" # Path to your whisper.cpp binary
WHISPER_MODEL = "models/ggml-base.en.bin"

def transcribe_audio(file_path: str) -> str:
    """
    Runs whisper.cpp on a wav file and returns transcribed text.
    """
    if not os.path.exists(file_path):
        return ""

    try:
        # Command: whisper-cpp -m <model> -f <audio> -nt (no timestamps)
        result = subprocess.run(
            [WHISPER_BIN, "-m", WHISPER_MODEL, "-f", file_path, "-nt"],
            capture_output=True, text=True
        )
        text = result.stdout.strip()
        
        # Simple cleanup
        if "[BLANK_AUDIO]" in text or not text:
            return ""
            
        return text
    except Exception as e:
        # Fallback error for when binary is missing
        return "[VOICE_NOT_READY] Please install whisper.cpp"

def record_mic(duration: int = 5, output_path: str = "temp_input.wav"):
    """
    Captures mic input using Mac's 'sox' or 'rec'.
    For simplicity, we execute a 'sox' command.
    """
    try:
        # Using 'sox' to record 16k mono wav (requirement for whisper)
        subprocess.run([
            "sox", "-d", "-r", "16000", "-c", "1", "-b", "16", 
            output_path, "trim", "0", str(duration)
        ], capture_output=True)
        return output_path
    except:
        return None
