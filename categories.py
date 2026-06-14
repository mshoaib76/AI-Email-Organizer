"""
Email category definitions for the classification agent.
Each category has a name, emoji, color, description, and keywords for AI/fallback matching.
"""

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class Category:
    """One email category with display info and keyword hints."""

    name: str  # Category ID like "BUSINESS"
    emoji: str  # Icon shown in terminal tables
    color: str  # Rich color name for terminal styling
    description: str  # Human-readable description for the AI prompt
    keywords: List[str] = field(default_factory=list)  # Words for fallback keyword matching


# All 15 categories — add keywords that help AI and fallback classifier
CATEGORIES: Dict[str, Category] = {
    "BUSINESS": Category(
        name="BUSINESS",
        emoji="💼",
        color="cyan",
        description="Work meetings, invoices, contracts, proposals, B2B communication",
        keywords=["meeting", "invoice", "contract", "proposal", "client", "project", "office", "deadline", "corporate"],
    ),
    "PERSONAL": Category(
        name="PERSONAL",
        emoji="👤",
        color="green",
        description="Family, friends, and personal messages",
        keywords=["family", "friend", "birthday", "personal", "mom", "dad", "love", "weekend plans"],
    ),
    "SOCIAL": Category(
        name="SOCIAL",
        emoji="📱",
        color="magenta",
        description="Facebook, LinkedIn, Twitter, Instagram notifications",
        keywords=["facebook", "linkedin", "twitter", "instagram", "notification", "follow", "like", "comment", "social"],
    ),
    "PROMOTIONAL": Category(
        name="PROMOTIONAL",
        emoji="🏷️",
        color="yellow",
        description="Sales, discounts, offers, and marketing emails",
        keywords=["sale", "discount", "offer", "promo", "marketing", "deal", "% off", "limited time", "coupon"],
    ),
    "URGENT": Category(
        name="URGENT",
        emoji="🚨",
        color="red",
        description="Deadlines, alerts, warnings, action required immediately",
        keywords=["urgent", "asap", "immediate", "action required", "expires", "warning", "alert", "critical", "overdue"],
    ),
    "FINANCE": Category(
        name="FINANCE",
        emoji="💰",
        color="green",
        description="Bank statements, transactions, receipts, billing",
        keywords=["bank", "statement", "transaction", "payment", "billing", "credit card", "account balance", "transfer"],
    ),
    "TRAVEL": Category(
        name="TRAVEL",
        emoji="✈️",
        color="blue",
        description="Flights, hotels, bookings, itineraries",
        keywords=["flight", "hotel", "booking", "itinerary", "airline", "reservation", "check-in", "trip", "travel"],
    ),
    "NEWSLETTER": Category(
        name="NEWSLETTER",
        emoji="📰",
        color="white",
        description="Subscriptions, digests, weekly updates",
        keywords=["newsletter", "digest", "weekly update", "subscription", "unsubscribe", "edition", "roundup"],
    ),
    "SPAM": Category(
        name="SPAM",
        emoji="🗑️",
        color="bright_black",
        description="Suspicious, phishing, or unwanted bulk mail",
        keywords=["winner", "lottery", "claim prize", "verify account", "suspended", "click here now", "free money"],
    ),
    "EDUCATIONAL": Category(
        name="EDUCATIONAL",
        emoji="📚",
        color="blue",
        description="Courses, webinars, study materials, certifications",
        keywords=["course", "webinar", "lesson", "certification", "learning", "tutorial", "study", "training"],
    ),
    "GOVERNMENT": Category(
        name="GOVERNMENT",
        emoji="🏛️",
        color="white",
        description="Official notices, tax, legal, civic communications",
        keywords=["government", "tax", "irs", "legal notice", "official", "civic", "dmv", "court", "jury duty"],
    ),
    "HEALTH": Category(
        name="HEALTH",
        emoji="🏥",
        color="red",
        description="Doctor appointments, medical reports, pharmacy",
        keywords=["doctor", "appointment", "medical", "pharmacy", "prescription", "health", "clinic", "hospital"],
    ),
    "SHOPPING": Category(
        name="SHOPPING",
        emoji="🛒",
        color="yellow",
        description="Order confirmations, shipping updates, Amazon, eBay",
        keywords=["order", "shipped", "delivery", "amazon", "ebay", "tracking", "package", "purchase", "receipt"],
    ),
    "JOB": Category(
        name="JOB",
        emoji="💼",
        color="cyan",
        description="Job offers, HR emails, LinkedIn jobs, interview invites",
        keywords=["job", "career", "interview", "recruiter", "hiring", "resume", "offer letter", "hr", "application"],
    ),
    "OTHER": Category(
        name="OTHER",
        emoji="📧",
        color="white",
        description="Anything that does not fit the categories above",
        keywords=[],  # Catch-all — no specific keywords
    ),
}


def get_category_names() -> List[str]:
    """Return a list of all category names (excluding OTHER last for prompts)."""

    names = [c.name for c in CATEGORIES.values() if c.name != "OTHER"]
    names.append("OTHER")  # OTHER always last as fallback
    return names


def get_category(name: str) -> Category:
    """Get a category by name; default to OTHER if unknown."""

    return CATEGORIES.get(name.upper(), CATEGORIES["OTHER"])


def build_category_prompt_text() -> str:
    """Build category list text for the AI classification prompt."""

    lines = []
    for cat in CATEGORIES.values():
        if cat.name == "OTHER":
            continue
        lines.append(f"- {cat.name}: {cat.description}")
    lines.append("- OTHER: Does not fit any category above")
    return "\n".join(lines)
