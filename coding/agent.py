"""
coding/agent.py
───────────────
Coding agent — understands a repo and can:
  • Review code
  • Generate new files
  • Modify existing code
  • Explain architecture

Uses Ollama directly (no external CLI required, aider integration optional).
"""

import os
import glob
from brain.ollama_client import generate_response, _call_ollama
from personality.voice import speak_sys, speak_success, speak_error

# Max source chars to feed LLM (context window guard)
MAX_CONTEXT_CHARS = 12_000

# File patterns to read from a repo
CODE_PATTERNS = [
    "**/*.py", "**/*.swift", "**/*.dart", "**/*.js", "**/*.ts",
    "**/*.kt", "**/*.java", "**/*.go", "**/*.rs", "**/*.md",
]

IGNORE_DIRS = {".git", "node_modules", ".build", "__pycache__", ".dart_tool", "build"}


def _collect_repo_files(repo_path: str) -> dict[str, str]:
    """Walk repo and collect source files. Returns {relative_path: content}."""
    files = {}
    for pattern in CODE_PATTERNS:
        for fpath in glob.glob(os.path.join(repo_path, pattern), recursive=True):
            # Skip ignored directories
            parts = set(fpath.replace(repo_path, "").split(os.sep))
            if parts & IGNORE_DIRS:
                continue
            try:
                with open(fpath, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()
                rel = os.path.relpath(fpath, repo_path)
                files[rel] = content
            except Exception:
                continue
    return files


def _build_repo_context(files: dict[str, str]) -> str:
    """
    Build a compact representation of the repo that fits in LLM context.
    Prioritises smaller files and entry points.
    """
    lines = []
    total = 0
    for rel, content in sorted(files.items(), key=lambda x: len(x[1])):
        snippet = content[:1500]
        chunk = f"\n### FILE: {rel}\n```\n{snippet}\n```"
        if total + len(chunk) > MAX_CONTEXT_CHARS:
            lines.append(f"\n### FILE: {rel}\n(truncated — too large)")
            break
        lines.append(chunk)
        total += len(chunk)
    return "\n".join(lines)


def run_coding_task(repo_path: str = ".", task: str = "") -> str:
    """
    Read a repo and perform the requested coding task.
    Returns a string report / generated code.
    """
    repo_path = os.path.expanduser(repo_path)
    if not os.path.isdir(repo_path):
        return f"Repo path nahi mila: {repo_path}"

    speak_sys(f"Repo padh rahi hoon: {repo_path}")
    files = _collect_repo_files(repo_path)

    if not files:
        return "Repo mein koi source file nahi mili."

    repo_ctx = _build_repo_context(files)
    speak_sys(f"{len(files)} files mili. AI ko de rahi hoon...")

    prompt = f"""
You are an expert software engineer.

Here is a codebase:
{repo_ctx}

Task: {task if task else "Review this codebase, summarise its architecture, and suggest improvements."}

Respond with:
1. What the code does
2. Your analysis / implementation
3. Any code changes (use diff format or full file blocks)

Be specific and technical. Code blocks should be copy-pasteable.
"""
    result = generate_response(prompt)

    # If the task involves writing a file, try to extract and save it
    if "write" in task.lower() or "create" in task.lower() or "generate" in task.lower():
        _try_extract_and_write(result, repo_path)

    return result


def _try_extract_and_write(response: str, repo_path: str) -> None:
    """
    If the LLM response contains a file block like:
      ### FILE: path/to/file.py
      ```python
      ...code...
      ```
    — write it to disk automatically.
    """
    import re
    pattern = r"### FILE: (.+?)\n```[a-z]*\n(.*?)```"
    matches = re.findall(pattern, response, re.DOTALL)
    for rel_path, code in matches:
        full_path = os.path.join(repo_path, rel_path.strip())
        os.makedirs(os.path.dirname(os.path.abspath(full_path)), exist_ok=True)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(code.strip())
        speak_success(f"File likh di: {rel_path.strip()}")
