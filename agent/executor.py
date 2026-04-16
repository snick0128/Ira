"""
agent/executor.py
─────────────────
Executes AI-generated action plans step by step.
Tool resolution is fully dynamic via the registry — no if/else branching.
"""
from urllib.parse import quote_plus

from tools.registry import get_tool
from safety.guard import evaluate_plan
from personality.voice import (
    speak_sys, speak_error, format_plan_display
)
from brain.ollama_client import generate_response
from personality.tone import build_persona_prompt
from executor.tool_executor import execute_action


def _step_to_action(step: dict) -> dict | None:
    """
    Convert legacy planner steps into structured action dicts for execute_action().
    """
    if not isinstance(step, dict):
        return None

    if isinstance(step.get("action"), dict):
        return step["action"]

    if "type" in step:
        action_type = step.get("type")
        if action_type:
            action = {"type": action_type}
            for key, value in step.items():
                if key != "type":
                    action[key] = value
            return action

    tool_name = step.get("tool", "")
    params = step.get("params", {}) or {}

    if tool_name == "open_app":
        app_name = params.get("name") or params.get("app_name")
        if app_name:
            return {"type": "open_app", "name": app_name}

    elif tool_name == "write_file":
        filename = params.get("filename") or params.get("path") or "output.txt"
        return {
            "type": "write_file",
            "filename": filename,
            "content": params.get("content", ""),
        }

    elif tool_name == "open_browser":
        url = params.get("url") or "https://google.com"
        return {"type": "open_url", "url": url}

    elif tool_name == "search_google":
        query = params.get("query", "")
        return {"type": "open_url", "url": f"https://www.google.com/search?q={quote_plus(query)}"}

    return None


def execute_plan(plan: dict, memory: dict, user_input: str = "") -> str:
    """
    Run a structured action plan produced by the planner.
    1. Safety check
    2. Display plan to user
    3. Execute each step in order
    4. Ask LLM to summarise results naturally using intent binding
    """

    # ── Safety gate ───────────────────────────────────────────────────────
    safety = evaluate_plan(plan)
    if not safety["approved"]:
        return f"Arre, ye security risk ho sakta hai: {safety['reason']}. Main ye nahi karungi."

    plan = safety["modified_plan"]
    steps = plan.get("steps", []) or []
    
    # ── Support legacy and action-list formats ─────
    structured_actions = plan.get("actions", []) or []
    if not steps and structured_actions:
        for action in structured_actions:
            steps.append({"tool": action.get("type", "action"), "action": action})

    if not steps:
        return "Maine plan dekha, par usme koi actionable steps nahi mile. Kya karna hai exactly?"

    # ── Show plan to user ─────────────────────────
    display_plan = plan if plan.get("steps") else {"steps": steps}
    print(format_plan_display(display_plan))

    # ── Execute each step ─────────────────────────
    results = []
    for i, step in enumerate(steps, 1):
        action = _step_to_action(step)
        
        if action:
            speak_sys(f"Step {i}/{len(steps)}: execute_action({action.get('type')})")
            print(f"\n[AGENT] Executing: {action}")
            action_result = execute_action(action)
            print(f"[AGENT] Result: {action_result}")
            
            success = action_result.get("success", False)
            msg = action_result.get("message", "Unknown error")
            
            results.append({
                "type": action.get("type"),
                "success": success,
                "message": msg,
                "path": action_result.get("path"),
                "url": action.get("url") or action.get("name")
            })

            if not success:
                speak_error(f"Step {i} fail hua: {msg}")
                break
            continue

    # ── Summarise results via LLM (Intent Bound) ──
    results_json = [{"step": i+1, **r} for i, r in enumerate(results)]
    user_emotion = memory.get("_last_emotion", "neutral")
    nickname = memory.get("nickname") or memory.get("name", "dost")
    
    summary_prompt = f"""
You are Ira, responding after executing tasks for {nickname}.

ORIGINAL USER INTENT: "{user_input}"
EXECUTION RESULTS: {results_json}

STRICT RESPONSE RULES:
1. ALWAYS answer the user's intent first based on the result.
2. If SUCCESS:
   - For open_url: Say you opened the URL. DO NOT hallucinate data from the page (scores, news, etc.) unless you specifically read it.
   - For write_file: Confirm the file was saved.
   - For open_app: Confirm the app is open.
3. If FAILED: Honestly state what failed and why.
4. TONE: Be concise, factual, and helpful. Reduce humor/fluff during tasks.
5. LANGUAGE: Natural Hinglish.

Example Success (URL): "I've opened the IPL match page for you. You can check the live score there."
Example Success (File): "Done. File saved at {results_json[0].get('path') if results else 'Documents'}."

Respond now in 1-2 sentences:
"""
    return generate_response(summary_prompt)
