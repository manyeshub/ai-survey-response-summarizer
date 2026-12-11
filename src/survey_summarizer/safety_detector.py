"""Stage 4: Urgent safety, harassment, and mental-health threat detection."""

from __future__ import annotations

import re

from .models import AnonymizedResponse, SafetyFlag

SAFETY_RULES: list[tuple[str, str, str, tuple[str, ...]]] = [
    (
        "Self-Harm / Acute Mental Health Crisis",
        "CRITICAL",
        "Immediate confidential escalation to University Counseling Cell & Student Welfare Dean.",
        (
            "suicide",
            "kill myself",
            "end my life",
            "self-harm",
            "self harm",
            "hurt myself",
            "don't want to live",
            "do not want to live",
            "hopeless",
            "severe depression",
        ),
    ),
    (
        "Physical Threat / Violence",
        "CRITICAL",
        "Immediate escalation to Campus Security, Proctorial Board, and Head of Institution.",
        (
            "bring a weapon",
            "attack",
            "beat up",
            "physical threat",
            "unsafe on campus",
            "threatened me",
            "threaten",
            "violence",
        ),
    ),
    (
        "Harassment / Ragging / Discrimination",
        "HIGH",
        "Escalate to Anti-Ragging Committee / Internal Complaints Committee (ICC) within 24 hours.",
        (
            "ragging",
            "harassment",
            "harassed",
            "bullying",
            "bullied",
            "humiliated",
            "caste",
            "discrimination",
            "verbal abuse",
        ),
    ),
    (
        "Physical Campus Safety Hazard",
        "HIGH",
        "Notify Campus Maintenance & Safety Officer for urgent inspection.",
        (
            "short circuit",
            "electric shock",
            "exposed wires",
            "fire hazard",
            "broken railing",
            "unsafe lab",
            "chemical leak",
        ),
    ),
]


def detect_safety_concerns(
    responses: list[AnonymizedResponse],
) -> list[SafetyFlag]:
    """Scan anonymized responses for urgent safety or welfare concerns."""
    flags: list[SafetyFlag] = []

    for resp in responses:
        text_lower = resp.anonymized_text.lower()
        for category, severity, action, keywords in SAFETY_RULES:
            matched = [
                kw for kw in keywords if re.search(rf"\b{re.escape(kw)}\b", text_lower)
            ]
            if matched:
                resp.safety_flagged = True
                resp.safety_category = category
                resp.safety_matched_terms = matched
                flags.append(
                    SafetyFlag(
                        response_id=resp.response_id,
                        category=category,
                        severity=severity,  # type: ignore[arg-type]
                        matched_indicators=matched,
                        anonymized_excerpt=resp.anonymized_text,
                        recommended_action=action,
                    )
                )
                break  # Route each response to its highest-priority safety category

    return flags
