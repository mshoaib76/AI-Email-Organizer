"""
Interactive prompts for the email agent (keeps main.py shorter).
"""

from typing import Dict, Optional, Tuple

from rich.console import Console
from rich.panel import Panel

console = Console()


def show_banner() -> None:
    """Print welcome ASCII art banner."""

    banner = r"""
    ╔═══════════════════════════════════════════════════╗
    ║     📧  EMAIL CLASSIFICATION AGENT  📧            ║
    ║     Smart Gemini-powered Gmail organizer          ║
    ╚═══════════════════════════════════════════════════╝
    """
    console.print(Panel(banner, border_style="bright_blue"))


def ask_int(prompt: str, default: int) -> int:
    """Ask user for a number; return default on empty input."""

    raw = console.input(f"{prompt} [{default}]: ").strip()
    if not raw:
        return default
    try:
        return max(1, int(raw))
    except ValueError:
        console.print("[yellow]Invalid number — using default.[/yellow]")
        return default


def ask_days_filter() -> Optional[int]:
    """Ask date filter: 7 days, 30 days, or all."""

    console.print("\nFilter by date:")
    console.print("  1) Last 7 days\n  2) Last 30 days\n  3) All time")
    choice = console.input("Choose [2]: ").strip() or "2"
    if choice == "1":
        return 7
    if choice == "3":
        return None
    return 30


def ask_classifier_mode(gemini_key: Optional[str]) -> bool:
    """Ask Gemini AI vs keyword-only mode."""

    if not gemini_key:
        console.print("[yellow]No GEMINI_API_KEY — using keyword-only mode.[/yellow]")
        return False
    console.print("\nClassifier: 1) Gemini AI  2) Keyword-only")
    return (console.input("Choose [1]: ").strip() or "1") != "2"


def ask_yes_no(prompt: str, default_yes: bool = True) -> bool:
    """Simple yes/no prompt."""

    hint = "Y/n" if default_yes else "y/N"
    raw = console.input(f"{prompt} ({hint}): ").strip().lower()
    if not raw:
        return default_yes
    return raw in ("y", "yes")


def collect_settings(env: Dict[str, str]) -> Tuple[int, Optional[int], bool, bool]:
    """Interactive prompts for fetch count, date filter, AI mode, auto-label."""

    max_emails = ask_int("\nHow many emails to fetch?", int(env.get("MAX_EMAILS", "50")))
    days = ask_days_filter()
    use_ai = ask_classifier_mode(env.get("GEMINI_API_KEY") or None)
    auto_label = ask_yes_no("\nApply Gmail labels based on classification?", default_yes=False)
    return max_emails, days, use_ai, auto_label
