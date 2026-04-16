"""
qa/agent.py
───────────
QA Agent — autonomously:
  1. Reads the codebase
  2. Infers product features using AI
  3. Generates test cases
  4. Simulates user flows
  5. Produces a bug / risk report
"""

import os
import json
from datetime import datetime

from brain.ollama_client import generate_response, _call_ollama
from personality.voice import speak_sys, speak_success
from coding.agent import _collect_repo_files, _build_repo_context

REPORTS_DIR = os.path.join(os.path.dirname(__file__), "..", "qa", "reports")


def _save_report(report: str, repo_name: str) -> str:
    os.makedirs(REPORTS_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fpath = os.path.join(REPORTS_DIR, f"qa_{repo_name}_{ts}.md")
    with open(fpath, "w", encoding="utf-8") as f:
        f.write(report)
    return fpath


def run_qa_on_repo(repo_path: str = ".") -> str:
    """
    Full QA pipeline on a repository.
    Returns a formatted bug/test report string, also saves to disk.
    """
    repo_path = os.path.expanduser(repo_path)
    if not os.path.isdir(repo_path):
        return f"Repo path nahi mila: {repo_path}"

    repo_name = os.path.basename(os.path.abspath(repo_path))
    speak_sys(f"QA shuru kar rahi hoon: {repo_name}")

    files = _collect_repo_files(repo_path)
    if not files:
        return "Repo mein koi source files nahi mili — QA nahi ho sakta."

    repo_ctx = _build_repo_context(files)
    speak_sys(f"{len(files)} files padhli. Feature inference...")

    # ── Step 1: Infer features ────────────────────────────────────────────
    feature_prompt = f"""
Analyse this codebase and list the main product features / modules.

Codebase:
{repo_ctx}

Return a JSON array of feature names. Example: ["User Auth", "Search", "Cart"]
Return ONLY the JSON array, no explanation.
"""
    raw_features = _call_ollama(feature_prompt, stream=False).strip().strip("```json").strip("```").strip()
    try:
        features = json.loads(raw_features)
    except Exception:
        features = ["Core Feature"]

    speak_sys(f"Features infer hue: {features}")

    # ── Step 2: Generate test cases ───────────────────────────────────────
    speak_sys("Test cases generate kar rahi hoon...")
    test_prompt = f"""
You are a QA engineer. Based on this codebase and features: {features}

Codebase:
{repo_ctx}

Generate detailed test cases covering:
1. Happy path tests
2. Edge cases
3. Error/failure scenarios
4. Security checks (if applicable)

Format as Markdown table with columns: | Test ID | Feature | Description | Expected Result | Priority |
"""
    test_cases = generate_response(test_prompt)

    # ── Step 3: Risk / Bug analysis ───────────────────────────────────────
    speak_sys("Potential bugs dhundh rahi hoon...")
    bug_prompt = f"""
Review this codebase as a senior QA engineer.

Codebase:
{repo_ctx}

Identify:
1. Potential bugs or crashes
2. Missing error handling
3. Security vulnerabilities
4. Performance concerns
5. Missing edge case handling

Format as Markdown with severity labels: 🔴 High / 🟡 Medium / 🟢 Low
"""
    bug_report = generate_response(bug_prompt)

    # ── Assemble final report ─────────────────────────────────────────────
    report = f"""# QA Report — {repo_name}
Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}

## Detected Features
{', '.join(features)}

---

## Test Cases
{test_cases}

---

## Bug & Risk Analysis
{bug_report}
"""

    fpath = _save_report(report, repo_name)
    speak_success(f"QA report save ho gayi: {fpath}")
    return report
