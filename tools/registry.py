"""
tools/registry.py
─────────────────
Tool definitions and dynamic registry.
Each tool is a plain Python function.
The executor calls them by name from the AI's plan — no if/else chains.
"""

import os
import subprocess
import webbrowser
import glob
from typing import Callable

from personality.voice import speak_sys, speak_success, speak_error


# ─── Individual Tool Implementations ─────────────────────────────────────────

def open_browser(url: str = "https://google.com", **_) -> str:
    speak_sys(f"Browser khol rahi hoon: {url}")
    webbrowser.open(url)
    return f"Opened browser: {url}"


def search_google(query: str = "", **_) -> str:
    url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    speak_sys(f"Search kar rahi hoon: {query}")
    webbrowser.open(url)
    return f"Searched Google for: {query}"


def play_music(query: str = "", **_) -> str:
    """Open Spotify / Apple Music / YouTube Music with the query."""
    if not query:
        url = "https://open.spotify.com"
    else:
        url = f"https://open.spotify.com/search/{query.replace(' ', '%20')}"
    speak_sys(f"Music play kar rahi hoon: {query or 'Spotify'}")
    webbrowser.open(url)
    return f"Opened Spotify for: {query}"


def open_app(app_name: str = "", **_) -> str:
    if not app_name:
        return "app_name not provided"
    speak_sys(f"App open kar rahi hoon: {app_name}")
    result = subprocess.run(["open", "-a", app_name], capture_output=True, text=True)
    if result.returncode == 0:
        speak_success(f"{app_name} khul gayi!")
        return f"Opened app: {app_name}"
    else:
        err = result.stderr.strip()
        speak_error(f"App open nahi hui: {err}")
        return f"Failed to open {app_name}: {err}"


def run_terminal(command: str = "", cwd: str = None, **_) -> str:
    if not command:
        return "No command provided"
    speak_sys(f"Terminal command: {command}")
    try:
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True,
            cwd=cwd, timeout=60
        )
        output = result.stdout.strip() or result.stderr.strip()
        return output or "(no output)"
    except subprocess.TimeoutExpired:
        return "[TIMEOUT] Command took too long"
    except Exception as e:
        return f"[ERROR] {e}"


def read_file(path: str = "", **_) -> str:
    if not path:
        return "path not provided"
    path = os.path.expanduser(path)
    if not os.path.exists(path):
        return f"File not found: {path}"
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        content = f.read()
    speak_sys(f"File padh li: {path}")
    return content[:8000]  # cap to avoid overwhelming LLM context


def write_file(path: str = "", content: str = "", **_) -> str:
    if not path:
        return "path not provided"
    path = os.path.expanduser(path)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    speak_success(f"File likh di: {path}")
    return f"Written: {path}"


def list_files(directory: str = ".", pattern: str = "*", **_) -> str:
    directory = os.path.expanduser(directory)
    if not os.path.isdir(directory):
        return f"Directory not found: {directory}"
    matches = glob.glob(os.path.join(directory, pattern))
    names = [os.path.relpath(m, directory) for m in sorted(matches)]
    speak_sys(f"Files list in: {directory}")
    return "\n".join(names) if names else "(empty directory)"


def delete_file(path: str = "", **_) -> str:
    path = os.path.expanduser(path)
    if not os.path.exists(path):
        return f"File not found: {path}"
    os.remove(path)
    speak_success(f"File delete kar di: {path}")
    return f"Deleted: {path}"


def learn_topic(topic: str = "", memory: dict = None, **_) -> str:
    """Proxy to knowledge engine — imported lazily to avoid circular imports."""
    from knowledge.engine import learn_topic as _learn
    return _learn(topic, memory)


def run_qa(repo_path: str = ".", **_) -> str:
    """Proxy to QA agent."""
    from qa.agent import run_qa_on_repo
    return run_qa_on_repo(repo_path)


def run_coding_agent(repo_path: str = ".", task: str = "", **_) -> str:
    """Proxy to coding agent."""
    from coding.agent import run_coding_task
    return run_coding_task(repo_path, task)


# ─── Registry ─────────────────────────────────────────────────────────────────

TOOL_REGISTRY: dict[str, Callable] = {
    "open_browser":      open_browser,
    "search_google":     search_google,
    "play_music":        play_music,
    "open_app":          open_app,
    "run_terminal":      run_terminal,
    "read_file":         read_file,
    "write_file":        write_file,
    "list_files":        list_files,
    "delete_file":       delete_file,
    "learn_topic":       learn_topic,
    "run_qa":            run_qa,
    "run_coding_agent":  run_coding_agent,
}


from typing import Optional

def get_tool(name: str) -> Optional[Callable]:
    """Look up a tool by name from the registry."""
    return TOOL_REGISTRY.get(name)
