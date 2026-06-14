"""
JSON helpers for the web frontend (stats, filters, category colors).
"""

from collections import Counter
from datetime import datetime, timezone
from typing import Any, Dict, List

from categories import CATEGORIES, get_category
from display import filter_by_category, filter_urgent_only

# Map Rich terminal color names to CSS hex for the web UI
CSS_COLORS = {
    "cyan": "#22d3ee",
    "green": "#4ade80",
    "magenta": "#e879f9",
    "yellow": "#facc15",
    "red": "#f87171",
    "blue": "#60a5fa",
    "white": "#e2e8f0",
    "bright_black": "#64748b",
}


def category_css_color(name: str) -> str:
    """Get hex color for a category badge."""

    cat = get_category(name)
    return CSS_COLORS.get(cat.color, "#94a3b8")


def list_categories_for_api() -> List[Dict[str, str]]:
    """Return all categories with emoji and colors for the frontend."""

    items = []
    for cat in CATEGORIES.values():
        items.append({
            "name": cat.name,
            "emoji": cat.emoji,
            "description": cat.description,
            "color": category_css_color(cat.name),
        })
    return items


def serialize_records(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Prepare email records for JSON (trim long body text)."""

    rows = []
    for r in records:
        rows.append({
            "id": r.get("id", ""),
            "subject": r.get("subject", ""),
            "sender": r.get("sender", ""),
            "snippet": r.get("snippet", ""),
            "date": r.get("date", ""),
            "category": r.get("category", "OTHER"),
            "emoji": get_category(r.get("category", "OTHER")).emoji,
            "color": category_css_color(r.get("category", "OTHER")),
            "confidence": r.get("confidence", 0),
            "is_urgent": bool(r.get("is_urgent")),
            "summary": r.get("summary", ""),
            "reason": r.get("reason", ""),
            "from_cache": bool(r.get("from_cache")),
        })
    return rows


def get_stats(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Category counts and urgent total for dashboard cards."""

    counts = Counter(r.get("category", "OTHER") for r in records)
    breakdown = []
    for name, count in counts.most_common():
        cat = get_category(name)
        breakdown.append({
            "category": name,
            "emoji": cat.emoji,
            "color": category_css_color(name),
            "count": count,
        })

    return {
        "total": len(records),
        "urgent": sum(1 for r in records if r.get("is_urgent")),
        "breakdown": breakdown,
    }


def get_chart_data(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Bar chart data sorted by count descending."""

    stats = get_stats(records)
    max_count = max((b["count"] for b in stats["breakdown"]), default=1)
    chart = []
    for item in stats["breakdown"]:
        pct = round((item["count"] / max_count) * 100) if max_count else 0
        chart.append({**item, "percent": pct})
    return chart


def get_priority_inbox(records: List[Dict[str, Any]], top_n: int = 5) -> List[Dict[str, Any]]:
    """Top urgent emails by confidence."""

    urgent = filter_urgent_only(records)
    urgent.sort(key=lambda x: float(x.get("confidence", 0)), reverse=True)
    return serialize_records(urgent[:top_n])


def get_daily_report(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Summary of emails received today."""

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
    breakdown = [{"category": k, "count": v} for k, v in counts.most_common()]

    return {
        "date": today.isoformat(),
        "total": len(today_records),
        "urgent": sum(1 for r in today_records if r.get("is_urgent")),
        "breakdown": breakdown,
    }


def filter_records(
    records: List[Dict[str, Any]],
    category: str = "",
    urgent_only: bool = False,
) -> List[Dict[str, Any]]:
    """Filter records for API list endpoint."""

    filtered = records
    if urgent_only:
        filtered = filter_urgent_only(filtered)
    if category:
        filtered = filter_by_category(filtered, category.upper())
    return serialize_records(filtered)
