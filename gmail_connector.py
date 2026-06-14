"""
Gmail connector — OAuth2 login and email fetching via the official Gmail API.
"""

import logging
import os
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from gmail_parse import parse_gmail_message

logger = logging.getLogger(__name__)

SCOPES_READONLY = ["https://www.googleapis.com/auth/gmail.readonly"]
SCOPES_MODIFY = ["https://www.googleapis.com/auth/gmail.modify"]


class GmailConnector:
    """Connects to Gmail, fetches emails, and optionally applies labels."""

    def __init__(
        self,
        credentials_path: str = "credentials.json",
        token_path: str = "token.json",
        allow_modify: bool = False,
    ) -> None:
        self.credentials_path = credentials_path
        self.token_path = token_path
        self.allow_modify = allow_modify
        self.service = None

    def connect(self) -> bool:
        """Authenticate with OAuth2; browser on first run, token.json after."""

        try:
            scopes = SCOPES_MODIFY if self.allow_modify else SCOPES_READONLY
            creds = None

            if os.path.exists(self.token_path):
                creds = Credentials.from_authorized_user_file(self.token_path, scopes)

            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    if not os.path.exists(self.credentials_path):
                        print(
                            "Gmail connection failed. Check if credentials.json exists.\n"
                            f"Expected: {os.path.abspath(self.credentials_path)}"
                        )
                        return False
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_path, scopes
                    )
                    creds = flow.run_local_server(port=0)

                with open(self.token_path, "w", encoding="utf-8") as f:
                    f.write(creds.to_json())

            self.service = build("gmail", "v1", credentials=creds)
            return True

        except FileNotFoundError:
            print("Gmail connection failed. Check if credentials.json exists.")
            logger.exception("credentials missing")
            return False
        except HttpError:
            print("Gmail connection failed. Check Google Cloud API access.")
            logger.exception("connect HTTP error")
            return False
        except Exception:
            print("Gmail connection failed. Check credentials.json is valid.")
            logger.exception("connect error")
            return False

    def _build_query(self, days: Optional[int]) -> str:
        """Gmail search query for date filter."""

        if days is None or days <= 0:
            return ""
        after = datetime.now(timezone.utc) - timedelta(days=days)
        return f"after:{after.strftime('%Y/%m/%d')}"

    def fetch_emails(
        self, max_results: int = 50, days: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Fetch inbox emails with subject, sender, snippet, date, labels, body."""

        if not self.service:
            print("Not connected to Gmail. Run connect() first.")
            return []

        try:
            query = self._build_query(days)
            kwargs: Dict[str, Any] = {
                "userId": "me",
                "maxResults": max_results,
                "labelIds": ["INBOX"],
            }
            if query:
                kwargs["q"] = query

            listed = self.service.users().messages().list(**kwargs).execute()
            emails: List[Dict[str, Any]] = []

            for ref in listed.get("messages", []):
                full = (
                    self.service.users()
                    .messages()
                    .get(userId="me", id=ref["id"], format="full")
                    .execute()
                )
                parsed = parse_gmail_message(full)
                if parsed:
                    emails.append(parsed)
            return emails

        except HttpError:
            print("Failed to fetch emails. Enable Gmail API in Google Cloud.")
            logger.exception("fetch HTTP error")
            return []
        except Exception:
            print("Failed to fetch emails. Check your connection.")
            logger.exception("fetch error")
            return []

    def apply_label(self, message_id: str, label_name: str) -> bool:
        """Apply EmailAgent/CATEGORY label (needs modify scope)."""

        if not self.service or not self.allow_modify:
            return False
        try:
            label_id = self._get_or_create_label(label_name)
            if not label_id:
                return False
            self.service.users().messages().modify(
                userId="me", id=message_id, body={"addLabelIds": [label_id]}
            ).execute()
            return True
        except HttpError:
            logger.exception("apply label HTTP error")
            return False
        except Exception:
            logger.exception("apply label error")
            return False

    def _get_or_create_label(self, label_name: str) -> Optional[str]:
        """Find or create label under EmailAgent/ prefix."""

        full_name = f"EmailAgent/{label_name}"
        try:
            labels = self.service.users().labels().list(userId="me").execute()
            for label in labels.get("labels", []):
                if label["name"] == full_name:
                    return label["id"]
            created = (
                self.service.users()
                .labels()
                .create(
                    userId="me",
                    body={
                        "name": full_name,
                        "labelListVisibility": "labelShow",
                        "messageListVisibility": "show",
                    },
                )
                .execute()
            )
            return created["id"]
        except HttpError:
            logger.exception("label create error")
            return None
