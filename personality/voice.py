"""
personality/voice.py
────────────────────
Ira's personality layer.
All terminal I/O goes through here — colors, tone, Hinglish flair.
"""

import sys

# ANSI color codes
CYAN   = "\033[96m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
RED    = "\033[91m"
BOLD   = "\033[1m"
DIM    = "\033[2m"
RESET  = "\033[0m"

IRA_TAG  = f"{BOLD}{CYAN}Ira ✦{RESET}"
USER_TAG = f"{BOLD}{GREEN}You{RESET}"
SYS_TAG  = f"{DIM}{YELLOW}[sys]{RESET}"


def speak(text: str) -> None:
    """Print Ira's response to terminal with styling."""
    print(f"\n{IRA_TAG}  {text}")


def speak_sys(text: str) -> None:
    """Print a system/status message (dimmer styling)."""
    print(f" {SYS_TAG} {DIM}{text}{RESET}")


def speak_warn(text: str) -> None:
    """Print a warning."""
    print(f"\n{BOLD}{YELLOW}⚠  {text}{RESET}")


def speak_error(text: str) -> None:
    """Print an error."""
    print(f"\n{BOLD}{RED}✖  {text}{RESET}")


def speak_success(text: str) -> None:
    """Print a success message."""
    print(f"\n{BOLD}{GREEN}✔  {text}{RESET}")


def ask(prompt: str) -> str:
    """Prompt user for input with styled prefix."""
    try:
        return input(f"\n{USER_TAG}  {prompt}> ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return "exit"


def get_input(label: str = "") -> str:
    """Read a user message from stdin."""
    try:
        return input(f"\n{USER_TAG}  {label}").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return "exit"


def divider() -> None:
    """Print a thin separator line."""
    print(f"\n{DIM}{'─' * 55}{RESET}")


def banner() -> None:
    """Print Ira's startup banner."""
    print(f"""
{BOLD}{CYAN}
  ██╗██████╗  █████╗ 
  ██║██╔══██╗██╔══██╗
  ██║██████╔╝███████║
  ██║██╔══██╗██╔══██║
  ██║██║  ██║██║  ██║
  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝
{RESET}{DIM}  Your local AI companion — powered by Ollama{RESET}
""")


def format_plan_display(plan: dict) -> str:
    """Pretty-print an action plan for the user."""
    lines = [f"{BOLD}📋 Action Plan:{RESET}"]
    for i, step in enumerate(plan.get("steps", []), 1):
        tool   = step.get("tool", "?")
        params = step.get("params", {})
        lines.append(f"  {i}. {CYAN}{tool}{RESET}  {DIM}{params}{RESET}")
    return "\n".join(lines)
