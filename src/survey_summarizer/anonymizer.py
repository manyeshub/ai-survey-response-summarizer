"""Stage 3: In-text PII and quasi-identifier anonymization."""

from __future__ import annotations

import re

from .models import AnonymizedResponse, RawSurveyResponse

# Ordered patterns to avoid partial overlaps
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(
    r"(?<!\d)(?:\+?\d{1,3}[\s-]?)?(?:\(?\d{3,5}\)?[\s-]?)?\d{5}[\s-]?\d{5}(?!\d)"
    r"|(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)"
)
IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
STUDENT_ID_RE = re.compile(
    r"\b(?:\d{2}[A-Za-z]{2,5}\d{2,4}|STU\d{3,5}|PRN\d{4,10}|ERP\d{4,10})\b",
    re.IGNORECASE,
)
ROLL_PHRASE_RE = re.compile(
    r"\b(?:roll\s*(?:no\.?|number)|id\s*(?:no\.?|number)|prn)\s*[:#-]?\s*[A-Za-z0-9-]{2,15}\b",
    re.IGNORECASE,
)
SELF_NAME_RE = re.compile(
    r"\b(?:[Mm]y name is|[Ii] am|[Ii]'m|[Tt]his is|[Rr]egards,|[Ss]incerely,|[Tt]hanks,)\s+"
    r"([A-Z][a-z]{1,20}(?:\s+[A-Z][a-z]{1,20}){0,2})\b"
)
FACULTY_NAME_RE = re.compile(
    r"\b(Prof\.?|Dr\.?|Mr\.?|Ms\.?|Mrs\.?)\s+([A-Z][a-z]{1,20}(?:\s+[A-Z][a-z]{1,20}){0,2})\b"
)


def anonymize_text(text: str) -> tuple[str, dict[str, int]]:
    """Redact emails, phone numbers, IDs, IPs, and names from free-text feedback."""
    counts: dict[str, int] = {
        "email": 0,
        "phone": 0,
        "ip_address": 0,
        "student_id": 0,
        "name": 0,
    }
    cleaned = text

    cleaned, n = EMAIL_RE.subn("[REDACTED_EMAIL]", cleaned)
    counts["email"] += n

    cleaned, n = PHONE_RE.subn("[REDACTED_PHONE]", cleaned)
    counts["phone"] += n

    cleaned, n = IP_RE.subn("[REDACTED_IP]", cleaned)
    counts["ip_address"] += n

    cleaned, n = ROLL_PHRASE_RE.subn("[REDACTED_ID]", cleaned)
    counts["student_id"] += n

    cleaned, n = STUDENT_ID_RE.subn("[REDACTED_ID]", cleaned)
    counts["student_id"] += n

    def _replace_self_name(match: re.Match[str]) -> str:
        counts["name"] += 1
        full = match.group(0)
        name_part = match.group(1)
        prefix = full[: len(full) - len(name_part)].rstrip()
        return f"{prefix} [REDACTED_NAME]"

    cleaned = SELF_NAME_RE.sub(_replace_self_name, cleaned)

    def _replace_faculty_name(match: re.Match[str]) -> str:
        counts["name"] += 1
        return f"{match.group(1)} [REDACTED_NAME]"

    cleaned = FACULTY_NAME_RE.sub(_replace_faculty_name, cleaned)

    # Clean up extra whitespace around redaction tokens
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()
    return cleaned, counts


def anonymize_responses(raw_responses: list[RawSurveyResponse]) -> list[AnonymizedResponse]:
    """Anonymize a list of raw responses into AnonymizedResponse objects."""
    results: list[AnonymizedResponse] = []
    for item in raw_responses:
        cleaned_text, redactions = anonymize_text(item.response_text)
        results.append(
            AnonymizedResponse(
                response_id=item.response_id,
                anonymized_text=cleaned_text,
                redactions_applied=redactions,
            )
        )
    return results
