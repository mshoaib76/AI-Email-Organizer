"""
Shared agent logic for CLI and web frontend.
Runs Gmail fetch + Gemini classification with optional progress callbacks.
"""

import logging
import os
import threading
import uuid
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

from dotenv import load_dotenv

from classifier import EmailClassifier
from display import merge_email_and_classification
from gmail_connector import GmailConnector

logger = logging.getLogger(__name__)

# Type for progress callback: (phase, current, total, message)
ProgressCallback = Callable[[str, int, int, str], None]

# Project folder (where .env and credentials.json live)
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))


def _resolve_path(path: str) -> str:
    """Turn relative paths into absolute paths inside the project folder."""

    if os.path.isabs(path):
        return path
    return os.path.join(PROJECT_ROOT, path)


def load_env() -> Dict[str, str]:
    """Load environment variables from .env file."""

    load_dotenv(os.path.join(PROJECT_ROOT, ".env"))
    return {
        "GMAIL_CREDENTIALS_PATH": _resolve_path(
            os.getenv("GMAIL_CREDENTIALS_PATH", "credentials.json")
        ),
        "GMAIL_TOKEN_PATH": _resolve_path(os.getenv("GMAIL_TOKEN_PATH", "token.json")),
        "GEMINI_API_KEY": os.getenv("GEMINI_API_KEY", ""),
        "GEMINI_MODEL": os.getenv("GEMINI_MODEL", "gemini-1.5-flash"),
        "MAX_EMAILS": os.getenv("MAX_EMAILS", "50"),
        "CACHE_ENABLED": os.getenv("CACHE_ENABLED", "true"),
    }


def run_pipeline(
    max_emails: int,
    days: Optional[int],
    use_ai: bool,
    auto_label: bool,
    env: Dict[str, str],
    on_progress: Optional[ProgressCallback] = None,
) -> Optional[List[Dict[str, Any]]]:
    """
    Connect to Gmail, fetch emails, classify, optionally label.
    Returns None if Gmail connection failed.
    """

    def report(phase: str, current: int, total: int, message: str) -> None:
        if on_progress:
            on_progress(phase, current, total, message)

    gmail = GmailConnector(
        credentials_path=env.get("GMAIL_CREDENTIALS_PATH", "credentials.json"),
        token_path=env.get("GMAIL_TOKEN_PATH", "token.json"),
        allow_modify=auto_label,
    )

    report("connecting", 0, 1, "Connecting to Gmail...")
    if not gmail.connect():
        return None

    report("fetching", 0, max_emails, "Fetching emails from inbox...")
    emails = gmail.fetch_emails(max_results=max_emails, days=days)
    report("fetching", len(emails), max_emails, f"Fetched {len(emails)} emails")

    if not emails:
        return []

    clf = EmailClassifier(
        api_key=env.get("GEMINI_API_KEY") or None,
        model_name=env.get("GEMINI_MODEL", "gemini-1.5-flash"),
        use_ai=use_ai,
        cache_enabled=env.get("CACHE_ENABLED", "true").lower() == "true",
    )

    results: List[Dict[str, Any]] = []
    total = len(emails)
    for i, email in enumerate(emails, start=1):
        report("classifying", i, total, f"Classifying email {i} of {total}...")
        results.append(clf.classify_one(email))

    records = merge_email_and_classification(emails, results)

    if auto_label:
        for i, rec in enumerate(records, start=1):
            report("labeling", i, len(records), "Applying Gmail labels...")
            gmail.apply_label(rec["id"], rec.get("category", "OTHER"))

    report("done", total, total, "Classification complete")
    return records


@dataclass
class JobState:
    """Tracks background classification job for the web UI."""

    job_id: str
    status: str = "pending"  # pending | running | done | error
    phase: str = "pending"
    progress: int = 0
    total: int = 0
    message: str = "Waiting to start..."
    records: List[Dict[str, Any]] = field(default_factory=list)
    error: str = ""


_jobs: Dict[str, JobState] = {}
_jobs_lock = threading.Lock()
_last_records: List[Dict[str, Any]] = []


def get_job(job_id: str) -> Optional[JobState]:
    """Return job state by ID."""

    with _jobs_lock:
        return _jobs.get(job_id)


def get_last_records() -> List[Dict[str, Any]]:
    """Return most recently classified emails."""

    return _last_records


def start_background_job(
    max_emails: int,
    days: Optional[int],
    use_ai: bool,
    auto_label: bool,
    env: Dict[str, str],
) -> str:
    """Start classification in a background thread; return job ID."""

    job_id = str(uuid.uuid4())
    job = JobState(job_id=job_id, total=max_emails)

    with _jobs_lock:
        _jobs[job_id] = job

    def worker() -> None:
        global _last_records

        def on_progress(phase: str, current: int, total: int, message: str) -> None:
            with _jobs_lock:
                job.status = "running"
                job.phase = phase
                job.progress = current
                job.total = max(total, 1)
                job.message = message

        try:
            records = run_pipeline(
                max_emails=max_emails,
                days=days,
                use_ai=use_ai,
                auto_label=auto_label,
                env=env,
                on_progress=on_progress,
            )

            with _jobs_lock:
                if records is None:
                    job.status = "error"
                    job.error = "Gmail connection failed. Check credentials.json exists."
                else:
                    job.status = "done"
                    job.records = records
                    job.phase = "done"
                    job.progress = job.total
                    job.message = f"Done — {len(records)} emails classified"
                    _last_records = records

        except Exception as exc:
            logger.exception("Background job failed")
            with _jobs_lock:
                job.status = "error"
                job.error = "Classification failed. See agent.log for details."
                job.message = str(exc)

    thread = threading.Thread(target=worker, daemon=True)
    thread.start()
    return job_id
