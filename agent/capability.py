"""
agent/capability.py
───────────────────
Registry of Ira's actual physical capabilities.
Prevents hallucinated actions by validating what tools are truly available.
"""

from tools.registry import TOOL_REGISTRY

def get_capabilities() -> dict:
    """
    Returns the current state of Ira's tools.
    """
    # Dynamically derive capabilities from the tool registry
    return {
        "read_files": "read_file" in TOOL_REGISTRY or "list_dir" in TOOL_REGISTRY,
        "write_files": "write_file" in TOOL_REGISTRY,
        "open_browser": "open_url" in TOOL_REGISTRY,
        "terminal_access": "run_command" in TOOL_REGISTRY,
        "communication": False, # Currently no Teams/Slack tools
        "task_management": "add_task" in TOOL_REGISTRY
    }

def check_intent_supported(intent_type: str) -> bool:
    """
    Checks if a high-level intent (e.g., 'send_message') is supported by current tools.
    """
    caps = get_capabilities()
    mapping = {
        "send_message": caps["communication"],
        "browser": caps["open_browser"],
        "coding": caps["write_files"] or caps["terminal_access"],
        "file_system": caps["read_files"]
    }
    return mapping.get(intent_type, True) # Default to true for social/chat
