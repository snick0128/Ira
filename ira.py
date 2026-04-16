import os
import json

MEMORY_FILE = "memory.json"
CONFIG_FILE = "config.json"

def load_memory():
    return json.load(open(MEMORY_FILE))

def load_config():
    return json.load(open(CONFIG_FILE))

def think(prompt):
    return os.popen(f'ollama run llama3 "{prompt}"').read()

def speak(text):
    print(f"\nIra: {text}")

def build_prompt(user_input, memory, config):
    return f"""
You are {config['name']}, a smart Indian assistant.

Personality:
- Friendly, natural Hinglish
- Talk like a real human (not AI)
- Keep responses short and practical

User Info:
Name: {memory['name']}
Role: {memory['role']}
Goal: {memory['goal']}

Conversation:
User: {user_input}
Ira:
"""

def main():
    memory = load_memory()
    config = load_config()

    speak(f"Hey {memory['name']} 🙂 Main Ira hoon. Batao kya karna hai?")

    while True:
        user_input = input("\nYou: ")

        if user_input.lower() in ["exit", "bye"]:
            speak("Theek hai, baad me milte hain 😄")
            break

        prompt = build_prompt(user_input, memory, config)
        response = think(prompt)

        speak(response)

if __name__ == "__main__":
    main()