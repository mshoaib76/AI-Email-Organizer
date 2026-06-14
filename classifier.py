"""
Email classifier — Google Gemini AI with keyword fallback and caching.
"""

import hashlib
import json
import logging
import os
import time
from typing import Any, Dict, List, Optional

import google.generativeai as genai
from google.api_core import exceptions as google_exceptions

from categories import CATEGORIES, build_category_prompt_text

logger = logging.getLogger(__name__)

ClassificationResult = Dict[str, Any]

CACHE_FILE = "output/classification_cache.json"
CONFIDENCE_THRESHOLD = 0.6  # Below this → OTHER
BATCH_SIZE = 10  # Process emails in batches to reduce rate limits
MAX_RETRIES = 3  # Retry Gemini calls on failure
DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"  # Fast, free-tier friendly model


class EmailClassifier:
    """Classifies emails using Google Gemini or keyword fallback."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: str = DEFAULT_GEMINI_MODEL,
        use_ai: bool = True,
        cache_enabled: bool = True,
    ) -> None:
        """Configure Gemini key, model, mode, and cache settings."""

        self.use_ai = use_ai and bool(api_key)  # AI only if key provided
        self.cache_enabled = cache_enabled
        self.cache: Dict[str, ClassificationResult] = {}
        self.model = None  # Gemini GenerativeModel instance

        if self.use_ai and api_key:
            genai.configure(api_key=api_key)  # Authenticate with Gemini API
            self.model = genai.GenerativeModel(
                model_name,
                generation_config=genai.GenerationConfig(
                    temperature=0.2,  # Low randomness for consistent labels
                    max_output_tokens=300,
                    response_mime_type="application/json",  # Force JSON output
                ),
            )

        if cache_enabled:
            self._load_cache()

    def _load_cache(self) -> None:
        """Load previous classifications from disk so we skip duplicates."""

        try:
            if os.path.exists(CACHE_FILE):
                with open(CACHE_FILE, "r", encoding="utf-8") as f:
                    self.cache = json.load(f)
        except (json.JSONDecodeError, OSError):
            self.cache = {}
            logger.warning("Could not load cache; starting fresh.")

    def _save_cache(self) -> None:
        """Persist cache to disk."""

        if not self.cache_enabled:
            return
        try:
            os.makedirs(os.path.dirname(CACHE_FILE), exist_ok=True)
            with open(CACHE_FILE, "w", encoding="utf-8") as f:
                json.dump(self.cache, f, indent=2)
        except OSError:
            logger.exception("Failed to save classification cache")

    @staticmethod
    def _cache_key(email: Dict[str, Any]) -> str:
        """Unique key from email id or content hash."""

        if email.get("id"):
            return str(email["id"])
        content = f"{email.get('subject','')}{email.get('sender','')}{email.get('snippet','')}"
        return hashlib.md5(content.encode()).hexdigest()

    def classify_all(self, emails: List[Dict[str, Any]]) -> List[ClassificationResult]:
        """Classify a list of emails in batches with progress-friendly structure."""

        results: List[ClassificationResult] = []

        for i in range(0, len(emails), BATCH_SIZE):
            batch = emails[i : i + BATCH_SIZE]
            for email in batch:
                results.append(self.classify_one(email))
            if i + BATCH_SIZE < len(emails):
                time.sleep(0.5)  # Small pause between batches for rate limits

        self._save_cache()
        return results

    def classify_one(self, email: Dict[str, Any]) -> ClassificationResult:
        """Classify a single email (cache → Gemini → fallback)."""

        key = self._cache_key(email)

        if self.cache_enabled and key in self.cache:
            cached = dict(self.cache[key])
            cached["from_cache"] = True
            return cached

        if self.use_ai and self.model:
            result = self._classify_with_gemini(email)
            if result:
                self.cache[key] = result
                return result
            print("Gemini classification unavailable — using keyword fallback.")

        result = self._classify_with_keywords(email)
        self.cache[key] = result
        return result

    def _classify_with_gemini(self, email: Dict[str, Any]) -> Optional[ClassificationResult]:
        """Call Google Gemini with retries; return None on persistent failure."""

        categories_text = build_category_prompt_text()
        prompt = f"""You are an email classification assistant. Classify this email into exactly ONE category.

Categories:
{categories_text}

Email:
Subject: {email.get('subject', '')}
From: {email.get('sender', '')}
Preview: {(email.get('body') or email.get('snippet', ''))[:1500]}

Return JSON only with these fields:
{{"category": "CATEGORY_NAME", "confidence": 0.0-1.0, "reason": "brief reason", "is_urgent": true/false, "summary": "one line summary"}}"""

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                response = self.model.generate_content(prompt)  # Call Gemini API
                text = (response.text or "").strip()
                parsed = self._parse_ai_response(text)
                if parsed:
                    return parsed

            except google_exceptions.ResourceExhausted:
                wait = 2 ** attempt
                logger.warning("Gemini rate limit; retry in %ss", wait)
                time.sleep(wait)
            except google_exceptions.GoogleAPIError as exc:
                logger.warning("Gemini API error attempt %s: %s", attempt, exc)
                time.sleep(1)
            except Exception:
                logger.exception("Unexpected Gemini classification error")
                break

        return None

    def _parse_ai_response(self, text: str) -> Optional[ClassificationResult]:
        """Parse JSON from Gemini; normalize category and confidence."""

        try:
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            data = json.loads(text.strip())
            category = str(data.get("category", "OTHER")).upper()
            if category not in CATEGORIES:
                category = "OTHER"

            confidence = float(data.get("confidence", 0.5))
            if confidence < CONFIDENCE_THRESHOLD:
                category = "OTHER"

            is_urgent = bool(data.get("is_urgent", False))
            if category == "URGENT":
                is_urgent = True

            return {
                "category": category,
                "confidence": round(confidence, 2),
                "reason": str(data.get("reason", "")),
                "is_urgent": is_urgent,
                "summary": str(data.get("summary", "")),
                "from_cache": False,
            }
        except (json.JSONDecodeError, TypeError, ValueError):
            logger.warning("Invalid Gemini JSON: %s", text[:200])
            return None

    def _classify_with_keywords(self, email: Dict[str, Any]) -> ClassificationResult:
        """Fallback: score categories by keyword matches in subject + body."""

        text = " ".join([
            email.get("subject", ""),
            email.get("sender", ""),
            email.get("snippet", ""),
            (email.get("body") or "")[:2000],
        ]).lower()

        best_category = "OTHER"
        best_score = 0

        for name, cat in CATEGORIES.items():
            if name == "OTHER" or not cat.keywords:
                continue
            score = sum(1 for kw in cat.keywords if kw.lower() in text)
            if score > best_score:
                best_score = score
                best_category = name

        confidence = min(0.55 + best_score * 0.1, 0.95) if best_score else 0.4
        is_urgent = best_category == "URGENT" or any(
            w in text for w in ["urgent", "asap", "action required", "immediate"]
        )

        return {
            "category": best_category if best_score else "OTHER",
            "confidence": round(confidence, 2),
            "reason": f"Keyword match score: {best_score}" if best_score else "No strong keyword match",
            "is_urgent": is_urgent,
            "summary": (email.get("subject") or "Email")[:80],
            "from_cache": False,
        }
