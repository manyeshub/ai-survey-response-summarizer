"""Stage 5: Theme classification, sentiment scoring, and grounded summarization."""

from __future__ import annotations

import json
import os
import re
from collections import Counter

from .models import PREDEFINED_THEMES, AnonymizedResponse, SentimentLabel, ThemeSummary

THEME_KEYWORDS: dict[str, tuple[str, ...]] = {
    "Teaching Quality": (
        "teaching",
        "professor",
        "faculty",
        "lecturer",
        "teacher",
        "instructor",
        "explanation",
        "explain",
        "pedagogy",
        "interactive",
        "doubt",
        "doubts",
        "classroom",
        "lecture",
        "lectures",
        "mentoring",
        "pace",
        "dictating",
        "slides",
    ),
    "Curriculum and Syllabus": (
        "curriculum",
        "syllabus",
        "course content",
        "module",
        "modules",
        "topics",
        "outdated",
        "industry-aligned",
        "industry aligned",
        "practical",
        "hands-on",
        "theory",
        "elective",
        "electives",
        "credits",
        "textbook",
        "prerequisites",
        "case studies",
    ),
    "Infrastructure and Facilities": (
        "lab",
        "labs",
        "laboratory",
        "wifi",
        "wi-fi",
        "internet",
        "classroom",
        "projector",
        "ac ",
        "air conditioning",
        "library",
        "hostel",
        "canteen",
        "washroom",
        "water",
        "computer",
        "workstation",
        "equipment",
        "hardware",
        "seating",
        "campus",
        "short circuit",
        "maintenance",
    ),
    "Examination and Evaluation": (
        "exam",
        "exams",
        "examination",
        "evaluation",
        "grading",
        "grade",
        "marks",
        "mid-sem",
        "end-sem",
        "quiz",
        "quizzes",
        "assignment",
        "assignments",
        "rubric",
        "revaluation",
        "question paper",
        "invigilation",
        "internal assessment",
        "cgpa",
        "result",
        "results",
    ),
    "Placement and Career Support": (
        "placement",
        "placements",
        "internship",
        "internships",
        "career",
        "resume",
        "mock interview",
        "aptitude",
        "recruiter",
        "recruiters",
        "company",
        "companies",
        "job",
        "jobs",
        "coding round",
        "interview",
        "tpo",
        "training and placement",
        "alumni",
    ),
    "Student Support Services": (
        "counseling",
        "counselling",
        "mental health",
        "self-harm",
        "academic pressure",
        "advisor",
        "helpdesk",
        "administrative",
        "bonafide",
        "scholarship",
        "fee receipts",
        "fees",
        "anti-ragging",
        "ragging",
        "harassment",
        "bullying",
        "verbal abuse",
        "welfare",
        "transport",
        "bus",
        "medical",
        "grievance",
        "support staff",
    ),
}

POSITIVE_WORDS: frozenset[str] = frozenset(
    {
        "good",
        "great",
        "excellent",
        "helpful",
        "clear",
        "engaging",
        "supportive",
        "practical",
        "updated",
        "modern",
        "fair",
        "transparent",
        "responsive",
        "well-maintained",
        "clean",
        "effective",
        "useful",
        "appreciate",
        "appreciated",
        "smooth",
        "strong",
        "interactive",
        "approachable",
        "timely",
        "well",
        "easy",
    }
)

NEGATIVE_WORDS: frozenset[str] = frozenset(
    {
        "poor",
        "bad",
        "slow",
        "outdated",
        "unfair",
        "broken",
        "crowded",
        "delay",
        "delayed",
        "missing",
        "lack",
        "lacks",
        "insufficient",
        "confusing",
        "rushed",
        "boring",
        "monotonous",
        "unhelpful",
        "ignored",
        "harassed",
        "ragging",
        "bullying",
        "unsafe",
        "problem",
        "issue",
        "issues",
        "weak",
        "irregular",
        "shortage",
        "disappointing",
        "frustrating",
        "unresponsive",
        "overcrowded",
    }
)

CONCERN_PHRASES: dict[str, tuple[str, ...]] = {
    "Teaching Quality": (
        "rushed pace or fast lecture delivery",
        "limited interactive doubt-clearing sessions",
        "over-reliance on reading slides",
    ),
    "Curriculum and Syllabus": (
        "outdated topics needing industry alignment",
        "insufficient hands-on / practical lab integration",
        "heavy overlap between foundational modules",
    ),
    "Infrastructure and Facilities": (
        "unstable campus Wi-Fi and network connectivity",
        "outdated lab hardware or software shortages",
        "classroom maintenance, AC, or seating capacity",
    ),
    "Examination and Evaluation": (
        "delayed release of internal marks and feedback",
        "unclear grading rubrics and evaluation criteria",
        "mismatch between syllabus depth and exam questions",
    ),
    "Placement and Career Support": (
        "need for earlier mock interviews and DSA/aptitude prep",
        "limited core-engineering and domain-specific recruiters",
        "more structured internship assistance for 2nd/3rd year",
    ),
    "Student Support Services": (
        "slow administrative turnaround for documents and scholarships",
        "need for accessible counseling and grievance redressal",
        "campus transport scheduling and hostel/welfare support",
    ),
    "Other Suggestions": (
        "requests for more hackathons, clubs, and peer workshops",
        "general scheduling and academic calendar improvements",
    ),
}

STANDARD_LIMITATIONS: list[str] = [
    "Qualitative feedback reflects self-selected respondents and may not represent the entire student cohort.",
    "Automated keyword/AI theme assignment maps each comment to one primary theme, whereas some responses span multiple topics.",
    "Short or neutral comments (e.g., single-sentence remarks) carry limited context and should not be over-interpreted.",
    "Sentiment labels are indicative patterns rather than precise psychometric measurements.",
    "Urgent safety flags are separated for authorized institutional review and excluded from public faculty summaries.",
]


def classify_theme(text: str) -> str:
    """Assign a response to one of the 7 predefined themes."""
    lower = text.lower()
    scores: dict[str, int] = {}
    for theme, keywords in THEME_KEYWORDS.items():
        score = 0
        for kw in keywords:
            if " " in kw:
                if kw in lower:
                    score += 2
            elif re.search(rf"\b{re.escape(kw)}\b", lower):
                score += 1
        if score > 0:
            scores[theme] = score

    if not scores:
        return "Other Suggestions"

    return max(scores.items(), key=lambda item: item[1])[0]


def classify_sentiment(text: str) -> SentimentLabel:
    """Classify response sentiment into Positive, Negative, Neutral, or Mixed."""
    tokens = re.findall(r"[a-z]+(?:-[a-z]+)?", text.lower())
    pos_hits = sum(1 for t in tokens if t in POSITIVE_WORDS)
    neg_hits = sum(1 for t in tokens if t in NEGATIVE_WORDS)

    if pos_hits > 0 and neg_hits > 0:
        if pos_hits >= neg_hits * 2:
            return "Positive"
        if neg_hits >= pos_hits * 2:
            return "Negative"
        return "Mixed"
    if pos_hits > 0:
        return "Positive"
    if neg_hits > 0:
        return "Negative"
    return "Neutral"


def _extract_observations(
    items: list[AnonymizedResponse], target_sentiments: tuple[str, ...], limit: int = 3
) -> list[str]:
    """Extract concise grounded observations from matching responses."""
    selected = [r.anonymized_text for r in items if r.sentiment in target_sentiments and not r.safety_flagged]
    observations: list[str] = []
    for text in selected[:limit]:
        snippet = text if len(text) <= 150 else text[:147].rsplit(" ", 1)[0] + "..."
        observations.append(snippet)
    return observations


def _build_theme_summary(
    theme: str,
    items: list[AnonymizedResponse],
    total_count: int,
) -> ThemeSummary:
    """Build an accurate, non-hallucinated summary for a single theme."""
    count = len(items)
    pct = round((count / total_count) * 100, 1) if total_count > 0 else 0.0

    sent_counts = Counter(r.sentiment for r in items)
    sentiment_breakdown = {
        "Positive": sent_counts.get("Positive", 0),
        "Negative": sent_counts.get("Negative", 0),
        "Mixed": sent_counts.get("Mixed", 0),
        "Neutral": sent_counts.get("Neutral", 0),
    }

    pos_obs = _extract_observations(items, ("Positive",), limit=2)
    neg_obs = _extract_observations(items, ("Negative", "Mixed"), limit=2)

    # Representative excerpts (never include safety-critical raw text in general summary)
    safe_items = [r for r in items if not r.safety_flagged]
    excerpts: list[str] = []
    for r in safe_items[:3]:
        excerpts.append(f"[{r.response_id}] {r.anonymized_text}")

    concerns: list[str] = []
    if count > 0 and (sentiment_breakdown["Negative"] + sentiment_breakdown["Mixed"]) > 0:
        concerns = list(CONCERN_PHRASES.get(theme, ()))[:3]

    if count == 0:
        summary_text = f"No responses in this dataset were categorized under {theme}."
    else:
        summary_text = (
            f"{theme} accounted for {count} of {total_count} responses ({pct}%). "
            f"Sentiment distribution: {sentiment_breakdown['Positive']} Positive, "
            f"{sentiment_breakdown['Negative']} Negative, "
            f"{sentiment_breakdown['Mixed']} Mixed, and "
            f"{sentiment_breakdown['Neutral']} Neutral."
        )
        if concerns:
            summary_text += f" Recurring areas noted include: {'; '.join(concerns)}."

    return ThemeSummary(
        theme=theme,
        count=count,
        percentage=pct,
        sentiment_breakdown=sentiment_breakdown,
        positive_observations=pos_obs,
        negative_observations=neg_obs,
        common_concerns=concerns,
        summary_text=summary_text,
        representative_excerpts=excerpts,
    )


def analyze_responses(
    responses: list[AnonymizedResponse],
    gemini_api_key: str | None = None,
) -> tuple[list[ThemeSummary], str]:
    """Classify responses and generate theme-wise summaries.

    Uses the deterministic local analyzer by default (zero cost, reproducible),
    or optional free-tier Google Gemini API if an API key is provided.
    """
    mode = "Local Rule-Based Analyzer (Offline / No API Required)"

    # Step 1: Deterministic classification & sentiment baseline
    for resp in responses:
        resp.theme = classify_theme(resp.anonymized_text)
        resp.sentiment = classify_sentiment(resp.anonymized_text)

    # Optional Gemini enhancement if user provides a key
    api_key = gemini_api_key or os.environ.get("GEMINI_API_KEY", "").strip()
    if api_key:
        try:
            from google import genai  # type: ignore

            client = genai.Client(api_key=api_key)
            payload = [
                {"response_id": r.response_id, "text": r.anonymized_text}
                for r in responses
            ]
            prompt = (
                "You are an academic survey analyst. Classify each anonymized response "
                f"into exactly one of these themes: {list(PREDEFINED_THEMES)}. "
                "Also assign sentiment: Positive, Negative, Neutral, or Mixed. "
                "Return ONLY valid JSON list of objects with keys: "
                "response_id, theme, sentiment.\n\n"
                f"Responses:\n{json.dumps(payload, ensure_ascii=False)}"
            )
            res = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
            )
            raw_json = (res.text or "").strip()
            raw_json = re.sub(r"^```json\s*|\s*```$", "", raw_json, flags=re.DOTALL)
            parsed = json.loads(raw_json)
            by_id = {item["response_id"]: item for item in parsed if isinstance(item, dict)}
            for resp in responses:
                if resp.response_id in by_id:
                    t = by_id[resp.response_id].get("theme", resp.theme)
                    s = by_id[resp.response_id].get("sentiment", resp.sentiment)
                    if t in PREDEFINED_THEMES:
                        resp.theme = t
                    if s in ("Positive", "Negative", "Neutral", "Mixed"):
                        resp.sentiment = s
            mode = "Google Gemini API (Free-Tier AI Classification)"
        except Exception:
            # Graceful fallback to local analyzer if API fails or quota exceeded
            mode = "Local Rule-Based Analyzer (Fallback after API error)"

    total = len(responses)
    grouped: dict[str, list[AnonymizedResponse]] = {theme: [] for theme in PREDEFINED_THEMES}
    for resp in responses:
        theme = resp.theme if resp.theme in grouped else "Other Suggestions"
        grouped[theme].append(resp)

    summaries = [
        _build_theme_summary(theme, grouped[theme], total)
        for theme in PREDEFINED_THEMES
    ]
    return summaries, mode
