"""End-to-end orchestrator and report exporter for Case Study 164."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import IO

import pandas as pd

from .analyzer import STANDARD_LIMITATIONS, analyze_responses
from .anonymizer import anonymize_responses
from .ingestion import ingest_dataframe, load_dataframe
from .models import PipelineResult
from .reviewer import create_review_record
from .safety_detector import detect_safety_concerns


def run_pipeline(
    source: str | Path | IO[bytes] | pd.DataFrame,
    survey_status: str = "closed",
    closed_at: str = "2026-12-10T23:59:00",
    text_column: str | None = None,
    gemini_api_key: str | None = None,
    reviewer_name: str = "Pending Human Review",
    reviewer_role: str = "IQAC / Academic Coordinator",
    approved: bool = False,
    filename: str | None = None,
) -> PipelineResult:
    """Execute all 6 stages of the privacy-preserving survey analysis pipeline."""
    if isinstance(source, pd.DataFrame):
        df = source.copy()
    else:
        df = load_dataframe(source, filename=filename)

    raw_responses, stripped_columns = ingest_dataframe(
        df,
        survey_status=survey_status,
        text_column=text_column,
    )
    anonymized = anonymize_responses(raw_responses)
    safety_flags = detect_safety_concerns(anonymized)
    theme_summaries, analysis_mode = analyze_responses(
        anonymized,
        gemini_api_key=gemini_api_key,
    )

    redaction_breakdown: dict[str, int] = {
        "email": 0,
        "phone": 0,
        "ip_address": 0,
        "student_id": 0,
        "name": 0,
    }
    for resp in anonymized:
        for key, val in resp.redactions_applied.items():
            redaction_breakdown[key] = redaction_breakdown.get(key, 0) + val

    total_pii = sum(redaction_breakdown.values())

    review_record = create_review_record(
        reviewer_name=reviewer_name,
        reviewer_role=reviewer_role,
        approved=approved,
    )

    return PipelineResult(
        total_responses=len(anonymized),
        survey_status=survey_status,
        closed_at=closed_at,
        analysis_mode=analysis_mode,
        stripped_columns=stripped_columns,
        total_pii_redactions=total_pii,
        redaction_breakdown=redaction_breakdown,
        theme_summaries=theme_summaries,
        anonymized_responses=anonymized,
        safety_flags=safety_flags,
        limitations=list(STANDARD_LIMITATIONS),
        review_record=review_record,
    )


def render_markdown_report(result: PipelineResult) -> str:
    """Render a clean, administrator-friendly Markdown report."""
    status_badge = "APPROVED FOR SHARING" if result.review_record.approved else "DRAFT - PENDING HUMAN REVIEW"
    lines: list[str] = [
        "# AI-Powered Survey Response Summarizer — Management Report",
        "",
        f"**Report Status:** {status_badge}  ",
        f"**Reviewer:** {result.review_record.reviewer_name} ({result.review_record.reviewer_role})  ",
        f"**Reviewed At:** {result.review_record.reviewed_at}  ",
        f"**Survey Status:** {result.survey_status.upper()} (Closed: {result.closed_at})  ",
        f"**Analysis Mode:** {result.analysis_mode}  ",
        f"**Total Responses Analyzed:** {result.total_responses}  ",
        f"**Identifying Columns Stripped:** {', '.join(result.stripped_columns) if result.stripped_columns else 'None detected'}  ",
        f"**In-Text PII Redactions Applied:** {result.total_pii_redactions} "
        f"(Names: {result.redaction_breakdown.get('name', 0)}, "
        f"IDs: {result.redaction_breakdown.get('student_id', 0)}, "
        f"Emails: {result.redaction_breakdown.get('email', 0)}, "
        f"Phones: {result.redaction_breakdown.get('phone', 0)}, "
        f"IPs: {result.redaction_breakdown.get('ip_address', 0)})  ",
        f"**Urgent Safety Flags Routed Separately:** {len(result.safety_flags)}",
        "",
        "---",
        "",
        "## 1. Theme-Wise Distribution",
        "",
        "| Theme | Response Count | Percentage | Positive | Negative | Mixed | Neutral |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]

    for ts in result.theme_summaries:
        sb = ts.sentiment_breakdown
        lines.append(
            f"| {ts.theme} | {ts.count} | {ts.percentage:.1f}% | "
            f"{sb.get('Positive', 0)} | {sb.get('Negative', 0)} | "
            f"{sb.get('Mixed', 0)} | {sb.get('Neutral', 0)} |"
        )

    lines.extend(["", "---", "", "## 2. Theme-Wise Summaries & Representative Anonymized Excerpts", ""])

    for ts in result.theme_summaries:
        lines.append(f"### {ts.theme} ({ts.count} responses — {ts.percentage:.1f}%)")
        lines.append("")
        lines.append(ts.summary_text)
        lines.append("")
        if ts.positive_observations:
            lines.append("**Positive Observations:**")
            for obs in ts.positive_observations:
                lines.append(f"- {obs}")
            lines.append("")
        if ts.negative_observations:
            lines.append("**Negative / Improvement Observations:**")
            for obs in ts.negative_observations:
                lines.append(f"- {obs}")
            lines.append("")
        if ts.common_concerns:
            lines.append("**Common Student Concerns:**")
            for c in ts.common_concerns:
                lines.append(f"- {c}")
            lines.append("")
        if ts.representative_excerpts:
            lines.append("**Representative Anonymized Excerpts:**")
            for ex in ts.representative_excerpts:
                lines.append(f"> {ex}")
            lines.append("")

    lines.extend(["---", "", "## 3. Urgent Safety Escalation Summary (Restricted)", ""])
    if not result.safety_flags:
        lines.append("No urgent safety or welfare concerns were detected in this survey batch.")
    else:
        lines.append(
            f"{len(result.safety_flags)} response(s) triggered safety indicators and were routed "
            "to the restricted institutional escalation queue (`safety_escalations.json`). "
            "Raw safety comments are excluded from general faculty circulation."
        )
        lines.append("")
        lines.append("| Response ID | Category | Severity | Recommended Institutional Action |")
        lines.append("| :--- | :--- | :---: | :--- |")
        for sf in result.safety_flags:
            lines.append(
                f"| {sf.response_id} | {sf.category} | {sf.severity} | {sf.recommended_action} |"
            )

    lines.extend(["", "---", "", "## 4. Limitations of Qualitative Interpretation", ""])
    for lim in result.limitations:
        lines.append(f"- {lim}")

    return "\n".join(lines) + "\n"


def export_outputs(result: PipelineResult, output_dir: str | Path) -> dict[str, Path]:
    """Write all structured and human-readable outputs to output_dir."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    md_path = out / "sample_summary_report.md"
    md_path.write_text(render_markdown_report(result), encoding="utf-8")

    # Aggregate report JSON (strictly excludes raw identifying metadata)
    aggregate_payload = {
        "total_responses": result.total_responses,
        "survey_status": result.survey_status,
        "closed_at": result.closed_at,
        "analysis_mode": result.analysis_mode,
        "stripped_columns": result.stripped_columns,
        "total_pii_redactions": result.total_pii_redactions,
        "redaction_breakdown": result.redaction_breakdown,
        "theme_summaries": [asdict(ts) for ts in result.theme_summaries],
        "safety_flag_count": len(result.safety_flags),
        "limitations": result.limitations,
        "review_record": asdict(result.review_record),
    }
    json_path = out / "sample_summary_report.json"
    json_path.write_text(json.dumps(aggregate_payload, indent=2), encoding="utf-8")

    # Separate individual anonymized comments store
    indiv_path = out / "separated_individual_comments.json"
    indiv_payload = [
        {
            "response_id": r.response_id,
            "theme": r.theme,
            "sentiment": r.sentiment,
            "anonymized_text": r.anonymized_text,
            "safety_flagged": r.safety_flagged,
        }
        for r in result.anonymized_responses
    ]
    indiv_path.write_text(json.dumps(indiv_payload, indent=2), encoding="utf-8")

    # Separate safety escalation queue
    safety_path = out / "safety_escalations.json"
    safety_path.write_text(
        json.dumps([asdict(sf) for sf in result.safety_flags], indent=2),
        encoding="utf-8",
    )

    # Human review record
    review_path = out / "review_record.json"
    review_path.write_text(
        json.dumps(asdict(result.review_record), indent=2),
        encoding="utf-8",
    )

    return {
        "markdown_report": md_path,
        "json_report": json_path,
        "individual_comments": indiv_path,
        "safety_escalations": safety_path,
        "review_record": review_path,
    }
