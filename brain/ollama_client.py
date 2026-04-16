"""
brain/ollama_client.py
─────────────────────
Low-level interface to the local Ollama server.
All AI decisions flow through here.
"""

import json
import requests
from typing import Optional

OLLAMA_BASE_URL = "http://localhost:11434"
DEFAULT_MODEL = "phi3"

def _call_ollama(prompt: str, model: str = DEFAULT_MODEL, stream: bool = False) -> str:
    """Raw POST to Ollama REST API. Supports token streaming."""
    url = f"{OLLAMA_BASE_URL}/api/generate"
    payload = {"model": model, "prompt": prompt, "stream": stream}
    
    try:
        if stream:
            full_response = []
            with requests.post(url, json=payload, stream=True, timeout=120) as r:
                if r.status_code == 404:
                    return f"[ERROR] Model '{model}' not found. Run 'ollama pull {model}' in terminal."
                r.raise_for_status()
                for line in r.iter_lines():
                    if line:
                        chunk = json.loads(line)
                        text = chunk.get("response", "")
                        if text:
                            print(text, end="", flush=True)
                            full_response.append(text)
                        if chunk.get("done"):
                            print() 
                            return "".join(full_response)
        else:
            resp = requests.post(url, json=payload, timeout=120)
            if resp.status_code == 404:
                return f"[ERROR] Model '{model}' not found. Run 'ollama pull {model}'."
            resp.raise_for_status()
            return resp.json().get("response", "").strip()

    except Exception as e:
        return f"[ERROR] Ollama communication failed: {e}"

def warm_up_model():
    """Pre-loads the model to avoid first-run delay."""
    from personality.voice import speak_sys
    speak_sys(f"Model ({DEFAULT_MODEL}) warm-up kar rahi hoon...")
    _call_ollama("hi", stream=False)

def generate_response(prompt: str, model: str = DEFAULT_MODEL, stream: bool = False) -> str:
    """Convenience function for chat responses."""
    return _call_ollama(prompt, model=model, stream=stream)


def generate_plan(user_input: str, context: dict, model: str = DEFAULT_MODEL) -> Optional[dict]:
    """
    Ask the AI to produce a structured JSON action plan.
    Returns a dict like:
      { "intent": "...", "steps": [ {"tool": "...", "params": {...}} ] }
    Returns None if no action is needed (pure conversation).
    """
    prompt = f"""
You are Ira's planning engine. Your job: decide if user input requires an action or just chat.

STRICT TOOL WHITELIST:
1. open_app  => {{"type": "open_app", "name": "App Name"}}
2. write_file => {{"type": "write_file", "filename": "name.txt", "content": "..."}}
3. open_url  => {{"type": "open_url", "url": "https://..."}}

REAL-TIME DATA RULE (CRITICAL):
If the answer requires real-world data (scores, weather, news, prices, stocks), you MUST use 'open_url' to let the user check. DO NOT answer from training data.

STRICT MAPPING RULES:
- If user asks for score/weather/latest news -> Use 'open_url' with a Google search or specific site.
- If user says "open notes" -> Use 'open_app'
- If user says "hi" or general conversation -> needs_action: false
- ONLY output valid JSON. No text.

User said: "{user_input}"

Output Schema:
{{
  "intent": "brief description",
  "needs_action": true|false,
  "actions": [
    {{ "type": "open_app|write_file|open_url", "params": {{ ... }} }}
  ]
}}
"""
    raw = _call_ollama(prompt, model=model, stream=False)
    raw = raw.strip().strip("```json").strip("```").strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"needs_action": False, "intent": "chat", "_raw": raw}


def extract_structured_data(text: str, schema_hint: str, model: str = DEFAULT_MODEL) -> dict:
    """
    Ask AI to extract structured JSON from free-form text.
    schema_hint describes what fields to pull out.
    """
    prompt = f"""
Extract structured data from the following text and return ONLY valid JSON.

Schema to extract: {schema_hint}

Text:
\"\"\"{text}\"\"\"

Return ONLY the JSON object. No explanation, no markdown.
"""
    raw = _call_ollama(prompt, model=model, stream=False)
    raw = raw.strip().strip("```json").strip("```").strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"_parse_error": True, "_raw": raw}
