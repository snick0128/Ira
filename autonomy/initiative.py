"""
autonomy/initiative.py
──────────────────────
The engine behind Ira's proactive behavior.
Decides when to speak or act without a direct command.
"""

from brain.ollama_client import _call_ollama
import json

def decide_proactivity(memory: dict) -> dict:
    """
    Analyzes system state and memory to see if Ira should intervene.
    """
    bond = memory.get("ira_state", {}).get("bond_level", 50)
    history = memory.get("history", [])
    emotion = memory.get("_last_emotion", "neutral")
    
    # Don't be too proactive if bond is low
    if bond < 30:
        return {"type": "ignore"}
        
    prompt = f"""
Analyze the current situation and decide if Ira should proactively speak or act.

Context:
- Recent History: {history[-3:] if history else "None"}
- User Last Emotion: {emotion}
- Bond Level: {bond}

Opportunities:
- User struggling with a task?
- System optimization needed?
- Chance to offer R&D/Learning?
- Just a social "check-in" needed?

Rules:
- type = "suggest | execute | ignore"
- Execute only for reading/analysis.
- Suggest for everything else.
- Ignore if user seems focused or nothing to add.

Return JSON ONLY:
{{
  "action": "short description",
  "type": "suggest | execute | ignore",
  "reason": "...",
  "priority": "low | medium | high",
  "message": "natural Hinglish suggestion"
}}
"""
    try:
        raw = _call_ollama(prompt, stream=False).strip().strip("```json").strip("```").strip()
        return json.loads(raw)
    except:
        return {"type": "ignore"}
