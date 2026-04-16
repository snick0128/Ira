"""
executor/tool_executor.py
─────────────────────────
Concrete local action execution for structured plans.
"""

import logging
import os
import subprocess
from urllib.parse import urlparse

LOG_FILE = os.path.join(os.path.dirname(__file__), "actions.log")
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

LOGGER = logging.getLogger("ira.tool_executor")
if not LOGGER.handlers:
    handler = logging.FileHandler(LOG_FILE)
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    LOGGER.addHandler(handler)
LOGGER.setLevel(logging.INFO)

APP_ALIASES = {
    "chrome": "Google Chrome",
    "google chrome": "Google Chrome",
    "vscode": "Visual Studio Code",
    "code": "Visual Studio Code",
    "terminal": "Terminal",
    "safari": "Safari",
    "notes": "Notes",
    "notepad": "Notes",
    "apple notes": "Notes",
}


def _normalize_app_name(app_name: str) -> str:
    normalized = (app_name or "").strip().lower()
    if not normalized:
        return ""
    return APP_ALIASES.get(normalized, normalized.capitalize())


def map_action_alias(action: dict) -> dict:
    """Corrects common hallucinated action types to supported ones."""
    if not isinstance(action, dict):
        return {}
    
    a_type = action.get("type", "").lower()
    
    # Map hallucinations to legitimate tools
    if a_type == "open_notes":
        return {"type": "open_app", "name": "Notes"}
    if a_type == "open_browser":
        return {"type": "open_url", "url": action.get("url", "https://google.com")}
    if a_type == "search_google":
        from urllib.parse import quote_plus
        q = action.get("query", "")
        return {"type": "open_url", "url": f"https://www.google.com/search?q={quote_plus(q)}"}
        
    return action


def normalize_action(action: dict) -> dict:
    """Standardizes action dict by flattening 'params' and applying aliases."""
    if not isinstance(action, dict):
        return {}

    # 1. Alias correction first
    action = map_action_alias(action)

    # 2. Parameter flattening
    params = action.get("params")
    if isinstance(params, dict):
        normalized = {**action, **params}
        normalized.pop("params", None)
        return normalized
    return action


REQUIRED_FIELDS = {
    "write_file": ["filename", "content"],
    "open_app": ["name"],
    "open_url": ["url"]
}


def validate_action(action: dict) -> tuple[bool, str | None]:
    """Checks if all required fields for the action type are present before execution."""
    action_type = action.get("type", "unknown")
    required = REQUIRED_FIELDS.get(action_type, [])
    for field in required:
        if field not in action:
            return False, f"Missing required field: '{field}' for action '{action_type}'"
    return True, None


def _safe_documents_path(filename: str) -> str:
    documents_root = os.path.abspath(os.path.expanduser("~/Documents"))
    os.makedirs(documents_root, exist_ok=True)

    requested = (filename or "output.txt").strip() or "output.txt"
    candidate = os.path.abspath(os.path.join(documents_root, requested))
    allowed_prefix = f"{documents_root}{os.sep}"
    if candidate != documents_root and not candidate.startswith(allowed_prefix):
        raise ValueError("Unsafe file path outside Documents directory.")
    if candidate == "/":
        raise ValueError("Unsafe root path write blocked.")
    return candidate


def _normalize_url(raw_url: str) -> str:
    url = (raw_url or "").strip()
    if not url:
        raise ValueError("URL is required for open_url action.")
    if "://" not in url:
        url = f"https://{url}"
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only http/https URLs are allowed.")
    return url


def execute_action(action: dict) -> dict:
    """
    Execute one structured action and return a machine-readable result dict.
    Result schema: { "success": bool, "message": str, "path": optional_str }
    """
    # ── Normalize & Validate ──────────────────────────────────────────
    action = normalize_action(action)
    print(f"\n[EXECUTOR] Normalized Action: {action}")
    
    valid, error_msg = validate_action(action)
    if not valid:
        print(f"[EXECUTOR] Validation Failed: {error_msg}")
        return {"success": False, "message": error_msg}

    action_type = action.get("type")
    LOGGER.info("Executing action: %s", action)

    try:
        if action_type == "open_app":
            app_name = _normalize_app_name(action.get("name", ""))
            result = subprocess.run(["open", "-a", app_name], capture_output=True, text=True)
            if result.returncode != 0:
                error = result.stderr.strip() or "unknown error"
                return {"success": False, "message": f"open_app failed: {error}"}
            return {"success": True, "message": f"Successfully opened {app_name}"}

        elif action_type == "write_file":
            filename = action.get("filename")
            content = action.get("content", "")
            path = _safe_documents_path(filename)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return {"success": True, "message": "File written successfully", "path": path}

        elif action_type == "open_url":
            url = _normalize_url(action.get("url"))
            result = subprocess.run(["open", url], capture_output=True, text=True)
            if result.returncode != 0:
                error = result.stderr.strip() or "unknown error"
                return {"success": False, "message": f"open_url failed: {error}"}
            return {"success": True, "message": f"Successfully opened URL: {url}"}

        print(f"[EXECUTOR] Unknown action type: {action_type}")
        return {"success": False, "message": f"Unknown action type: {action_type}"}

    except Exception as exc:
        LOGGER.exception("Action execution failed: %s", exc)
        print(f"[EXECUTOR] Exception: {exc}")
        return {"success": False, "message": str(exc)}
