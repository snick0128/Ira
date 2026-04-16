"""
brain/onboarding.py
───────────────────
AI-driven self-initialization.
Ira generates questions dynamically, listens to free-form answers,
and extracts a structured profile via the LLM — zero hardcoded fields.
"""

from brain.ollama_client import _call_ollama, extract_structured_data
from personality.voice import speak, get_input, divider, speak_sys
from personality.tone import build_onboarding_prompt, build_extraction_prompt
from memory.store import save_memory

MAX_QUESTIONS = 6


def run_onboarding() -> dict:
    """
    Run the AI-driven onboarding loop.
    Returns a populated memory dict with name, nickname, role, goal.
    """
    speak("Arre! Lagta hai pehli baar aa rahe ho 😊  Thoda introduce karo apne aap ko.")
    speak("Main kuch sawaal poochungi — bas normally jawab do, koi form nahi bharna 😄")
    divider()

    conversation_log = []   # list of (question, answer) pairs

    for q_num in range(1, MAX_QUESTIONS + 1):
        # Build context from answers so far
        context_str = "\n".join(
            f"Q: {q}\nA: {a}" for q, a in conversation_log
        )

        # Ask AI to generate the next question
        prompt = build_onboarding_prompt(q_num, context_str)
        ai_question = _call_ollama(prompt, stream=False).strip()

        # AI signals it has enough info
        if "ONBOARDING_COMPLETE" in ai_question:
            speak_sys("Got enough info — wrapping up onboarding.")
            break

        # Display AI's question and get user answer
        speak(ai_question)
        user_answer = get_input()

        if user_answer.lower() in ("exit", "quit", "skip"):
            speak("Theek hai, baad mein bata dena 😄  Abhi ke liye guess kar leti hoon.")
            break

        conversation_log.append((ai_question, user_answer))

    # ── Extract structured profile from conversation ──────────────────────
    full_convo = "\n".join(
        f"Ira: {q}\nUser: {a}" for q, a in conversation_log
    )

    speak_sys("Profile extract kar rahi hoon...")
    schema_hint = '{"name": "", "nickname": "", "role": "", "goal": ""}'
    profile = extract_structured_data(full_convo, schema_hint)

    # Fallbacks if extraction missed anything
    if profile.get("_parse_error"):
        speak("Kuch confusion ho gayi parsing mein — basic info set kar deti hoon.")
        profile = {
            "name": conversation_log[0][1] if conversation_log else "Dost",
            "nickname": "",
            "role": "Developer",
            "goal": "General help",
        }

    # Guarantee nickname
    if not profile.get("nickname"):
        profile["nickname"] = profile.get("name", "").split()[0] or "V"

    memory = {
        "name": profile.get("name", "Dost"),
        "nickname": profile.get("nickname", "Dost"),
        "role": profile.get("role", "Developer"),
        "goal": profile.get("goal", "General help"),
        "preferences": {},
        "topics_learned": [],
        "history": [],
    }

    save_memory(memory)

    divider()
    speak(
        f"Nice to meet you {memory['nickname']} 🎉  "
        f"Main yaad rakh lungi — {memory['role']}, goal: {memory['goal']}"
    )
    return memory
