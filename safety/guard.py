"""
safety/guard.py
───────────────
Risk classification and action blocking.
AI assigns each plan a risk level: low / medium / high / critical.
Critical actions are blocked. High-risk ones require user confirmation.
"""

import json
from brain.ollama_client import _call_ollama
from personality.voice import speak_warn, speak_error, ask

# Commands that are ALWAYS blocked regardless of context
HARD_BLOCKED_PATTERNS = [
    "rm -rf /",
    "rm -rf /*",
    "sudo rm -rf",
    "mkfs",
    "dd if=/dev/zero",
    ":(){:|:&};:",   # fork bomb
    "chmod -R 777 /",
    "chown -R",
    "> /dev/sda",
]

# System directories that should never be touched
PROTECTED_PATHS = [
    "/System", "/usr", "/bin", "/sbin", "/etc",
    "/private", "/var/db", "/Library/Extensions",
]


def _contains_hard_block(command: str) -> bool:
    """Check if a terminal command matches any hard-blocked pattern."""
    lower = command.lower().replace("  ", " ").strip()
    for pattern in HARD_BLOCKED_PATTERNS:
        if pattern in lower:
            return True
    for path in PROTECTED_PATHS:
        if path.lower() in lower and ("rm" in lower or "delete" in lower or "format" in lower):
            return True
    return False


def _classify_risk(plan: dict) -> dict:
    """
    Ask AI to assess the risk level of each step in the plan.
    Returns enriched plan with risk metadata.
    """
    prompt = f"""
You are a safety classifier for an AI assistant running on macOS.

Evaluate this action plan and assign it a SINGLE overall risk level:
- "low"      — safe, reversible, no system changes
- "medium"   — reads files, searches web, opens apps
- "high"     — writes/deletes user files, runs terminal commands, installs software
- "critical" — modifies system files, formats drives, mass deletion, privilege escalation

Plan:
{json.dumps(plan, indent=2)}

Reply with ONLY this JSON (no markdown):
{{"risk_level": "<low|medium|high|critical>", "reason": "<one line why>"}}
"""
    raw = _call_ollama(prompt, stream=False).strip().strip("```json").strip("```").strip()
    try:
        result = json.loads(raw)
        return result
    except json.JSONDecodeError:
        # Default to medium on parse failure
        return {"risk_level": "medium", "reason": "could not assess — defaulting to medium"}


def evaluate_plan(plan: dict) -> dict:
    """
    Main safety evaluation entry point.
    Returns dict:
      { "approved": bool, "risk_level": str, "reason": str, "modified_plan": dict }
    """
    steps = plan.get("steps", [])

    # ── Hard-block check first (no LLM needed) ────────────────────────────
    for step in steps:
        if step.get("tool") == "run_terminal":
            cmd = step.get("params", {}).get("command", "")
            if _contains_hard_block(cmd):
                speak_error(
                    f"🚫 Ye command run nahi kar sakti — bahut dangerous hai!\n"
                    f"   Blocked: `{cmd}`"
                )
                return {
                    "approved": False,
                    "risk_level": "critical",
                    "reason": "Hard-blocked dangerous command detected.",
                    "modified_plan": plan,
                }

    # ── AI risk classification ─────────────────────────────────────────────
    risk_info = _classify_risk(plan)
    level  = risk_info.get("risk_level", "medium")
    reason = risk_info.get("reason", "")

    if level == "critical":
        speak_error(f"🚫 Critical risk — action blocked!\n   Reason: {reason}")
        return {"approved": False, "risk_level": level, "reason": reason, "modified_plan": plan}

    if level == "high":
        speak_warn(f"⚠  High-risk action detected!\n   Reason: {reason}")
        confirm = ask("Pakka karna chahte ho? (yes/no) ").lower()
        if confirm not in ("yes", "y", "haan", "ha", "ok"):
            speak_warn("Action cancel kar diya. Koi baat nahi 😊")
            return {"approved": False, "risk_level": level, "reason": "User cancelled.", "modified_plan": plan}

    return {"approved": True, "risk_level": level, "reason": reason, "modified_plan": plan}
