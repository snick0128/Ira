import os
import json

def think(prompt):
    return os.popen(f'ollama run llama3 "{prompt}"').read()

def speak(text):
    print(f"\nIra: {text}")

def setup_memory():
    speak("Hi… I think this is my first time here 🙂")
    speak("Mujhe tumhare baare me thoda jaana hoga.")

    name = input("Tumhara naam: ")
    role = input("Tum kya karte ho: ")
    goal = input("Tum mujhe kis kaam ke liye use karna chahte ho: ")

    memory = {
        "name": name,
        "role": role,
        "goal": goal,
        "preferences": {},
        "history": []
    }

    with open("memory.json", "w") as f:
        json.dump(memory, f, indent=2)

    speak(f"Nice to meet you {name} 😄 Main yaad rakhungi.")

def setup_config():
    config = {
        "name": "Ira",
        "personality": "friendly intelligent Indian assistant",
        "tone": "hinglish",
        "mode": "balanced"
    }

    with open("config.json", "w") as f:
        json.dump(config, f, indent=2)

    speak("Maine apni personality set kar li hai.")

def setup_knowledge():
    os.makedirs("knowledge", exist_ok=True)
    speak("Mera knowledge system ready hai.")

def self_reflection():
    speak("Main samajhne ki koshish kar rahi hoon ki mujhe kya banna hai...")

    plan = think("""
You are Ira, a personal AI assistant.

Explain briefly:
- what kind of assistant you want to be
- how you will help the user daily

Keep it natural and human-like.
""")

    print(plan)

def main():
    speak("Initializing…")

    if not os.path.exists("memory.json"):
        setup_memory()

    if not os.path.exists("config.json"):
        setup_config()

    if not os.path.exists("knowledge"):
        setup_knowledge()

    self_reflection()

    speak("Ab main ready hoon 🙂")

if __name__ == "__main__":
    main()