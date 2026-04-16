"""
config/settings.py
──────────────────
Global settings and environment checks.
"""

import os
import json

CONFIG_FILE = os.path.join(os.path.dirname(__file__), "..", "config.json")

DEFAULT_CONFIG = {
    "name": "Ira",
    "version": "1.0.0",
    "model": "llama3",
    "ollama_url": "http://localhost:11434/api/generate",
    "personality_mode": "friendly"
}

def load_config():
    if not os.path.exists(CONFIG_FILE):
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG
    try:
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    except:
        return DEFAULT_CONFIG

def save_config(config):
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=2)
