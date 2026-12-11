"""Automated unit and end-to-end tests for Case Study 164."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from survey_summarizer.anonymizer import anonymize_text
from survey_summarizer.ingestion import ingest_dataframe
from survey_summarizer.models import PREDEFINED_THEMES
from survey_summarizer.pipeline import export_outputs, run_pipeline


def test_post_closure_gate_blocks_open_survey() -> None:
    df = pd.DataFrame({"response_text": ["Good teaching"]})
    with pytest.raises(ValueError, match="closed"):
        ingest_dataframe(df, survey_status="open")


def test_in_text_pii_redaction() -> None:
    text = (
        "I am Aarav Deshmukh (roll no 25CSE001). Email me at aarav@example.edu "
        "or call 9800000001 from IP 10.10.1.11."
    )
    cleaned, counts = anonymize_text(text)
    assert "Aarav Deshmukh" not in cleaned
    assert "25CSE001" not in cleaned
    assert "aarav@example.edu" not in cleaned
    assert "9800000001" not in cleaned
    assert "10.10.1.11" not in cleaned
    assert counts["name"] >= 1
    assert counts["student_id"] >= 1
    assert counts["email"] == 1
    assert counts["phone"] == 1
    assert counts["ip_address"] == 1


def test_full_pipeline_on_60_synthetic_responses(tmp_path: Path) -> None:
    csv_path = Path("data/synthetic_responses.csv")
    result = run_pipeline(
        source=csv_path,
        survey_status="closed",
        reviewer_name="Test Reviewer",
        approved=True,
    )

    assert result.total_responses == 60
    assert len(result.theme_summaries) == 7
    assert [ts.theme for ts in result.theme_summaries] == list(PREDEFINED_THEMES)
    assert sum(ts.count for ts in result.theme_summaries) == 60
    assert round(sum(ts.percentage for ts in result.theme_summaries), 1) == 100.0
    assert result.total_pii_redactions == 10
    assert len(result.safety_flags) == 3

    # Verify raw student names do not leak into anonymized outputs
    for resp in result.anonymized_responses:
        assert "aarav.deshmukh@example.edu" not in resp.anonymized_text
        assert "9800000038" not in resp.anonymized_text

    # Verify export outputs
    paths = export_outputs(result, tmp_path)
    for path in paths.values():
        assert path.exists()


def test_excel_dataset_loads_identically() -> None:
    xlsx_path = Path("data/synthetic_responses.xlsx")
    result = run_pipeline(source=xlsx_path, survey_status="closed", approved=False)
    assert result.total_responses == 60
    assert sum(ts.count for ts in result.theme_summaries) == 60
