"""
Email Classification Agent — main entry point (terminal UI).
"""

import logging
import sys
from typing import Any, Dict, List, Optional

from tqdm import tqdm

from agent_service import load_env, run_pipeline as service_run_pipeline
from categories import CATEGORIES, get_category_names
from display import (
    filter_by_category,
    filter_urgent_only,
    save_results,
    show_daily_report,
    show_priority_inbox,
    show_results_table,
    show_stats_dashboard,
)
from prompts import ask_yes_no, collect_settings, console, show_banner

LOG_FILE = "agent.log"


def setup_logging() -> None:
    """Log errors to agent.log (not shown as raw tracebacks to user)."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[logging.FileHandler(LOG_FILE, encoding="utf-8")],
    )


def run_pipeline_cli(
    max_emails: int,
    days: Optional[int],
    use_ai: bool,
    auto_label: bool,
    env: Dict[str, str],
) -> Optional[List[Dict[str, Any]]]:
    """Run classification with terminal progress messages."""

    pbar = {"obj": None}

    def on_progress(phase: str, current: int, total: int, message: str) -> None:
        if phase == "connecting":
            console.print("\n[bold]Connecting to Gmail...[/bold]")
        elif phase == "fetching" and current == 0:
            console.print(f"[green]Connected.[/green] Fetching up to {max_emails} emails...")
        elif phase == "classifying":
            if pbar["obj"] is None:
                console.print("\n[bold]Classifying emails...[/bold]")
                pbar["obj"] = tqdm(total=total, desc="Classifying", unit="email")
            pbar["obj"].n = current
            pbar["obj"].refresh()
        elif phase == "labeling":
            console.print("\n[bold]Applying Gmail labels...[/bold]")
        elif phase == "done" and pbar["obj"]:
            pbar["obj"].close()

    records = service_run_pipeline(
        max_emails=max_emails,
        days=days,
        use_ai=use_ai,
        auto_label=auto_label,
        env=env,
        on_progress=on_progress,
    )

    if records is None:
        return None
    if not records:
        console.print("[yellow]No emails found with current filters.[/yellow]")
    return records


def post_results_menu(records: List[Dict[str, Any]]) -> bool:
    """Menu after results; False = exit, True = re-run."""

    while True:
        console.print(
            "\n[bold]What next?[/bold]\n"
            "  1) Save  2) Urgent only  3) Filter category\n"
            "  4) Priority inbox  5) Daily report  6) Stats chart\n"
            "  7) Re-run  8) Exit"
        )
        choice = console.input("Choose [8]: ").strip() or "8"

        if choice == "1":
            save_results(records)
        elif choice == "2":
            show_results_table(filter_urgent_only(records), title="Urgent Only")
        elif choice == "3":
            console.print("Categories: " + ", ".join(get_category_names()))
            cat = console.input("Category name: ").strip().upper()
            if cat in CATEGORIES:
                show_results_table(filter_by_category(records, cat), title=cat)
            else:
                console.print("[red]Unknown category.[/red]")
        elif choice == "4":
            show_priority_inbox(records)
        elif choice == "5":
            show_daily_report(records)
        elif choice == "6":
            show_stats_dashboard(records)
        elif choice == "7":
            return True
        else:
            console.print("\n[green]Goodbye! 👋[/green]")
            return False


def main() -> None:
    """Load .env, run agent loop, exit gracefully."""

    setup_logging()
    env = load_env()
    show_banner()

    try:
        while True:
            settings = collect_settings(env)
            records = run_pipeline_cli(*settings, env=env)

            if records is None:
                if not ask_yes_no("Retry connection?", default_yes=True):
                    break
                continue

            if records:
                show_results_table(records)
                if ask_yes_no("\nSave results now?", default_yes=True):
                    save_results(records)

            if not post_results_menu(records or []):
                break

    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted. Exiting safely.[/yellow]")
    except Exception:
        console.print("[red]Something went wrong. See agent.log for details.[/red]")
        logging.exception("main error")
        sys.exit(1)


if __name__ == "__main__":
    main()
