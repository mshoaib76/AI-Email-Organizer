"""
Save classified emails to JSON and CSV files.
"""

import json
import logging
import os
from typing import Any, Dict, List

import pandas as pd
from rich.console import Console

logger = logging.getLogger(__name__)
console = Console()

OUTPUT_DIR = "output"
JSON_PATH = os.path.join(OUTPUT_DIR, "classified_emails.json")
CSV_PATH = os.path.join(OUTPUT_DIR, "classified_emails.csv")


def save_results(records: List[Dict[str, Any]]) -> bool:
    """Save JSON and CSV exports to output folder."""

    try:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        rows = [
            {
                "id": r.get("id", ""),
                "subject": r.get("subject", ""),
                "sender": r.get("sender", ""),
                "date": r.get("date", ""),
                "category": r.get("category", ""),
                "confidence": r.get("confidence", ""),
                "is_urgent": r.get("is_urgent", False),
                "summary": r.get("summary", ""),
                "reason": r.get("reason", ""),
            }
            for r in records
        ]

        with open(JSON_PATH, "w", encoding="utf-8") as f:
            json.dump(rows, f, indent=2, ensure_ascii=False)

        pd.DataFrame(rows).to_csv(CSV_PATH, index=False, encoding="utf-8")
        console.print(f"\n[green]Saved:[/green] {JSON_PATH}\n[green]Saved:[/green] {CSV_PATH}")
        return True

    except OSError:
        print("Could not save results. Check write permissions for the output folder.")
        logger.exception("save results error")
        return False
