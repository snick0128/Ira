"""
agent/planner.py
────────────────
Converts user input into either:
  • A structured action plan  (needs_action=True)
  • A plain chat response     (needs_action=False)

Injects relevant knowledge into the decision prompt.
"""

from brain.ollama_client import generate_plan, generate_response
from knowledge.engine import retrieve_knowledge
from personality.tone import build_persona_prompt
from personality.voice import speak_sys
from memory.store import get_session_summary


def decide(user_input: str, memory: dict) -> dict:
    """
    Core routing function.
    """
    from awareness.self import detect_self_reference, update_subject_context

    # ── Self-Awareness Detection ──────────────────────────────────────────
    awareness = detect_self_reference(user_input, memory)
    subject = awareness.get("subject", "external")
    update_subject_context(memory, awareness)
    
    # ── Inject relevant knowledge ─────────────────────────────────────────
    # If it's a specific question, check learned topics
    context_snippets = retrieve_knowledge(user_input)
    context = ""
    if context_snippets:
        speak_sys("Learned knowledge check kar rahi hoon...")
        context = f"Relevant previously learned information:\n{context_snippets}"

    # ── Check Cache ──
    from performance.cache import get_cached_response, cache_response
    cached = get_cached_response(user_input)
    if cached:
        return {"mode": "chat", "plan": None, "response": cached}

    # ── Ask LLM to decide action vs chat ─────────────────────────────────
    from agent.capability import check_intent_supported
    plan = generate_plan(user_input, memory)

    if plan.get("needs_action"):
        # Validate Capability
        if not check_intent_supported(plan.get("intent", "")):
            speak_sys("Limitation detected: Action not supported.")
            context += "\n[SYSTEM NOTE: limited_capability detected. You cannot perform this action yet. Offer a manual alternative.]"
        else:
            return {"mode": "action", "plan": plan, "response": None}

    # ── Pure chat — build a Hinglish response ─────────────────────────────
    user_emotion = memory.get("_last_emotion", "neutral")
    session_summary = get_session_summary()
    if session_summary:
        context = f"{context}\nSession context (latest interactions):\n{session_summary}".strip()
    persona = build_persona_prompt(memory, extra_context=context, user_emotion=user_emotion, subject=subject)
    full_prompt = f"{persona}\n\nUser: {user_input}\nIra:"
    
    # generate_response with stream=True will print to console real-time.
    response = generate_response(full_prompt, stream=True)
    cache_response(user_input, response)

    return {"mode": "chat", "plan": None, "response": response}
