"""Stage 6: Human-in-the-loop verification and approval gate."""

from __future__ import annotations

from datetime import datetime, timezone

from .models import ReviewRecord

DEFAULT_CHECKLIST_ITEMS: dict[str, str] = {
    "pii_removed": "All direct identifiers (names, emails, phones, roll numbers, IPs) removed.",
    "counts_verified": "Theme-wise counts and percentages match the processed dataset.",
    "individual_separated": "Individual comments are separated from aggregate institutional findings.",
    "safety_routed": "Urgent safety/harassment flags routed to authorized institutional cells.",
    "limitations_included": "Qualitative interpretation limitations are clearly disclosed.",
}


def create_review_record(
    reviewer_name: str = "Pending Human Review",
    reviewer_role: str = "IQAC / Academic Coordinator",
    approved: bool = False,
    checklist_verified: dict[str, bool] | None = None,
    notes: str = "",
) -> ReviewRecord:
    """Create a human verification record for auditability."""
    verified = checklist_verified or {key: approved for key in DEFAULT_CHECKLIST_ITEMS}
    if approved and not all(verified.values()):
        raise ValueError("Cannot approve report until all privacy & quality checklist items are verified.")

    return ReviewRecord(
        approved=approved,
        reviewer_name=reviewer_name.strip() or "Pending Human Review",
        reviewer_role=reviewer_role.strip() or "Academic Reviewer",
        reviewed_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        checklist_verified=verified,
        notes=notes.strip(),
    )
