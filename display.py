"""
Terminal display and file export for classified emails using Rich.
"""

import logging
from collections import Counter
from datetime import datetime, timezone
from typing import Any, Dict, List

from rich.console import Console
from rich.progress_bar import ProgressBar
from rich.table import Table
from rich.text import Text
from rich.panel import Panel
from categories import get_category

logger = logging.getLogger(__name__)

console = Console()

# Re-export for main.py convenience
from file_export import save_results  # noqa: E402


def merge_email_and_classification(
    emails: List[Dict[str, Any]],
    classifications: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Combine raw email data with classification results into one record per email."""

    merged = []
    for email, clf in zip(emails, classifications):
        merged.append({**email, **clf})
    return merged


def show_results_table(records: List[Dict[str, Any]], title: str = "Classified Emails") -> None:
    """Print main results table with category, sender, subject, confidence bar."""

    table = Table(title=title, show_lines=False, expand=True)
    table.add_column("#", style="dim", width=4)
    table.add_column("Category", width=14)
    table.add_column("Sender", width=22, overflow="fold")
    table.add_column("Subject", width=30, overflow="fold")
    table.add_column("Conf.", width=8)
    table.add_column("Urgent?", width=7)
    table.add_column("Date", width=12)

    for idx, row in enumerate(records, start=1):
        cat = get_category(row.get("category", "OTHER"))
        sender = _shorten(row.get("sender", ""), 28)
        subject = _shorten(row.get("subject", ""), 35)
        conf = float(row.get("confidence", 0))
        urgent = "YES" if row.get("is_urgent") else "-"
        date_str = _format_date(row.get("date", ""))

        cat_text = Text(f"{cat.emoji} {cat.name}", style=cat.color)
        conf_bar = _confidence_bar(conf)

        row_style = None
        if row.get("is_urgent"):
            row_style = "bold red"
        elif cat.name == "PROMOTIONAL":
            row_style = "yellow"

        table.add_row(
            str(idx),
            cat_text,
            sender,
            subject,
            conf_bar,
            urgent,
            date_str,
            style=row_style,
        )

    console.print(table)
    show_category_stats(records)


def _confidence_bar(confidence: float) -> ProgressBar:
    """Rich progress bar representing confidence 0–1."""

    pct = max(0.0, min(1.0, confidence))
    bar = ProgressBar(total=100, completed=int(pct * 100), width=8)
    return bar


def _shorten(text: str, max_len: int) -> str:
    """Truncate long strings for table columns."""

    text = text.replace("\n", " ").strip()
    if len(text) <= max_len:
        return text
    return text[: max_len - 3] + "..."


def _format_date(date_str: str) -> str:
    """Show short date for table."""

    if not date_str:
        return "-"
    try:
        dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        return dt.strftime("%Y-%m-%d")
    except ValueError:
        return date_str[:10] if len(date_str) >= 10 else date_str


def show_category_stats(records: List[Dict[str, Any]]) -> None:
    """Print one-line category counts at bottom of results."""

    counts = Counter(r.get("category", "OTHER") for r in records)
    parts = [f"{cat}: {counts[cat]} emails" for cat in sorted(counts.keys())]
    console.print("\n[bold]Category breakdown:[/bold] " + " | ".join(parts))


def show_stats_dashboard(records: List[Dict[str, Any]]) -> None:
    """Bonus: bar chart of category counts in terminal."""

    counts = Counter(r.get("category", "OTHER") for r in records)
    if not counts:
        return

    max_count = max(counts.values())
    console.print(Panel("[bold]Stats Dashboard[/bold]", border_style="blue"))

    for cat_name, count in counts.most_common():
        cat = get_category(cat_name)
        bar_width = int((count / max_count) * 30) if max_count else 0
        bar_chars = "█" * bar_width  # Simple terminal bar chart
        console.print(f"  {cat.emoji} {cat_name:14} [{cat.color}]{bar_chars}[/] {count}")


def show_priority_inbox(records: List[Dict[str, Any]], top_n: int = 5) -> None:
    """Bonus: top N urgent emails by confidence."""

    urgent = [r for r in records if r.get("is_urgent")]
    urgent.sort(key=lambda x: float(x.get("confidence", 0)), reverse=True)
    top = urgent[:top_n]

    if not top:
        console.print("\n[yellow]No urgent emails found in this batch.[/yellow]")
        return

    console.print(Panel(f"[bold red]Priority Inbox — Top {len(top)} Urgent[/bold red]"))
    for i, row in enumerate(top, 1):
        cat = get_category(row.get("category", "OTHER"))
        console.print(
            f"  {i}. [{cat.color}]{cat.emoji} {row.get('subject', '')[:60]}[/] "
            f"— {row.get('sender', '')[:40]}"
        )


def show_daily_report(records: List[Dict[str, Any]]) -> None:
    """Bonus: summary of emails from today."""

    today = datetime.now(timezone.utc).date()
    today_records = []

    for r in records:
        try:
            dt = datetime.fromisoformat(str(r.get("date", "")).replace("Z", "+00:00"))
            if dt.date() == today:
                today_records.append(r)
        except ValueError:
            continue

    counts = Counter(r.get("category", "OTHER") for r in today_records)
    urgent_count = sum(1 for r in today_records if r.get("is_urgent"))

    lines = [
        f"Date: {today.isoformat()}",
        f"Total emails today: {len(today_records)}",
        f"Urgent: {urgent_count}",
    ]
    for cat, n in counts.most_common():
        lines.append(f"  {cat}: {n}")

    console.print(Panel("\n".join(lines), title="Daily Report", border_style="green"))


def filter_by_category(records: List[Dict[str, Any]], category: str) -> List[Dict[str, Any]]:
    """Return only records matching category name (case-insensitive)."""

    cat_upper = category.upper()
    return [r for r in records if r.get("category", "").upper() == cat_upper]


def filter_urgent_only(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Return only urgent flagged emails."""

    return [r for r in records if r.get("is_urgent")]
