"""Data models and constants for the AI-Powered Survey Response Summarizer."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

PREDEFINED_THEMES: tuple[str, ...] = (
    "Teaching Quality",
    "Curriculum and Syllabus",
    "Infrastructure and Facilities",
    "Examination and Evaluation",
    "Placement and Career Support",
    "Student Support Services",
    "Other Suggestions",
)

SentimentLabel = Literal["Positive", "Negative", "Neutral", "Mixed"]


@dataclass(frozen=True)
class RawSurveyResponse:
    """Represents a raw row loaded from the exported survey CSV/Excel file."""

    response_id: str
    response_text: str
    submitted_at: str = ""
    raw_metadata: dict[str, str] = field(default_factory=dict)


@dataclass
class AnonymizedResponse:
    """Represents a cleaned, PII-redacted response ready for analysis."""

    response_id: str
    anonymized_text: str
    redactions_applied: dict[str, int] = field(default_factory=dict)
    theme: str = "Other Suggestions"
    sentiment: SentimentLabel = "Neutral"
    safety_flagged: bool = False
    safety_category: str = ""
    safety_matched_terms: list[str] = field(default_factory=list)


@dataclass
class SafetyFlag:
    """Represents an urgent safety/welfare concern routed for institutional review."""

    response_id: str
    category: str
    severity: Literal["HIGH", "CRITICAL"]
    matched_indicators: list[str]
    anonymized_excerpt: str
    recommended_action: str


@dataclass
class ThemeSummary:
    """Aggregate summary for one predefined theme."""

    theme: str
    count: int
    percentage: float
    sentiment_breakdown: dict[str, int]
    positive_observations: list[str]
    negative_observations: list[str]
    common_concerns: list[str]
    summary_text: str
    representative_excerpts: list[str]


@dataclass
class ReviewRecord:
    """Human-in-the-loop verification record required before sharing results."""

    approved: bool
    reviewer_name: str
    reviewer_role: str
    reviewed_at: str
    checklist_verified: dict[str, bool] = field(default_factory=dict)
    notes: str = ""


@dataclass
class PipelineResult:
    """Complete output of the survey analysis pipeline."""

    total_responses: int
    survey_status: str
    closed_at: str
    analysis_mode: str
    stripped_columns: list[str]
    total_pii_redactions: int
    redaction_breakdown: dict[str, int]
    theme_summaries: list[ThemeSummary]
    anonymized_responses: list[AnonymizedResponse]
    safety_flags: list[SafetyFlag]
    limitations: list[str]
    review_record: ReviewRecord
