"""
Helper: parse Gmail API message payloads into plain email dicts.
"""

import base64
import logging
from email.utils import parsedate_to_datetime
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


def parse_gmail_message(message: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Convert raw Gmail API message into subject, sender, body, etc."""

    try:
        headers = {
            h["name"].lower(): h["value"]
            for h in message.get("payload", {}).get("headers", [])
        }
        subject = headers.get("subject", "(No Subject)")
        sender = headers.get("from", "Unknown")
        date_raw = headers.get("date", "")
        snippet = message.get("snippet", "")
        labels = message.get("labelIds", [])
        body = extract_body(message.get("payload", {}))

        date_iso = date_raw
        try:
            if date_raw:
                date_iso = parsedate_to_datetime(date_raw).isoformat()
        except (TypeError, ValueError):
            pass

        return {
            "id": message["id"],
            "subject": subject,
            "sender": sender,
            "snippet": snippet,
            "date": date_iso,
            "labels": labels,
            "body": body or snippet,
        }
    except Exception:
        logger.exception("parse message error for id=%s", message.get("id"))
        return None


def extract_body(payload: Dict[str, Any]) -> str:
    """Extract plain-text (or HTML) body from MIME payload."""

    if payload.get("body", {}).get("data"):
        text = decode_body_data(payload["body"]["data"])
        if text:
            return text[:5000]

    for part in payload.get("parts", []):
        if part.get("mimeType") == "text/plain" and part.get("body", {}).get("data"):
            text = decode_body_data(part["body"]["data"])
            if text:
                return text[:5000]
        if part.get("parts"):
            nested = extract_body(part)
            if nested:
                return nested

    for part in payload.get("parts", []):
        if part.get("mimeType") == "text/html" and part.get("body", {}).get("data"):
            return decode_body_data(part["body"]["data"])[:5000]

    return ""


def decode_body_data(data: str) -> str:
    """Decode base64url Gmail body data to UTF-8 text."""

    try:
        return base64.urlsafe_b64decode(data).decode("utf-8", errors="replace")
    except Exception:
        return ""
