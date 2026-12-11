"""Command-line interface for running the Survey Response Summarizer."""

from __future__ import annotations

import argparse
from pathlib import Path

from .pipeline import export_outputs, run_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Case Study 164: AI-Powered Survey Response Summarizer CLI"
    )
    parser.add_argument(
        "--input",
        default="data/synthetic_responses.csv",
        help="Path to CSV or Excel survey export.",
    )
    parser.add_argument(
        "--survey-status",
        default="closed",
        help="Must be 'closed' to trigger post-closure analysis.",
    )
    parser.add_argument(
        "--closed-at",
        default="2026-12-10T23:59:00",
        help="Timestamp when the survey closed.",
    )
    parser.add_argument(
        "--output-dir",
        default="outputs",
        help="Directory to write generated reports.",
    )
    parser.add_argument(
        "--approve-as",
        default="Dr. A. Kulkarni (IQAC Coordinator)",
        help="Reviewer name to record human approval.",
    )
    args = parser.parse_args()

    result = run_pipeline(
        source=Path(args.input),
        survey_status=args.survey_status,
        closed_at=args.closed_at,
        reviewer_name=args.approve_as,
        approved=True,
    )
    paths = export_outputs(result, args.output_dir)
    print(f"Processed {result.total_responses} responses ({result.total_pii_redactions} PII redactions).")
    print(f"Safety flags detected: {len(result.safety_flags)}")
    for label, path in paths.items():
        print(f"  - {label}: {path}")


if __name__ == "__main__":
    main()
