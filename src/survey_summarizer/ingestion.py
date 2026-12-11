"""Stage 1 & 2: Post-closure gate, CSV/Excel ingestion, and identifying field stripping."""

from __future__ import annotations

from pathlib import Path
from typing import IO, Any

import pandas as pd

from .models import RawSurveyResponse

IDENTIFYING_COLUMNS: frozenset[str] = frozenset(
    {
        "student_id",
        "student_name",
        "name",
        "full_name",
        "first_name",
        "last_name",
        "email",
        "email_address",
        "phone",
        "phone_number",
        "mobile",
        "mobile_number",
        "contact",
        "roll_number",
        "roll_no",
        "prn",
        "erp_id",
        "ip_address",
        "section",
        "batch",
        "username",
        "timestamp",
        "submitted_at",
    }
)

TEXT_COLUMN_CANDIDATES: tuple[str, ...] = (
    "response_text",
    "feedback",
    "comment",
    "comments",
    "response",
    "open_ended_feedback",
    "student_feedback",
    "suggestions",
)

ID_COLUMN_CANDIDATES: tuple[str, ...] = (
    "response_id",
    "resp_id",
    "id",
    "serial_no",
    "sr_no",
)


def verify_survey_closed(survey_status: str) -> None:
    """Enforce that analysis only runs after survey closure."""
    if survey_status.strip().lower() != "closed":
        raise ValueError(
            "Analysis blocked: survey_status must be 'closed' before processing "
            "student feedback."
        )


def load_dataframe(source: str | Path | IO[bytes], filename: str | None = None) -> pd.DataFrame:
    """Load a CSV or Excel (.xlsx/.xls) survey export into a DataFrame."""
    name = (filename or str(source)).lower()
    if name.endswith(".xlsx") or name.endswith(".xls"):
        df = pd.read_excel(source)
    else:
        df = pd.read_csv(source)
    df.columns = [str(col).strip() for col in df.columns]
    return df


def detect_text_column(df: pd.DataFrame) -> str:
    """Find the most likely open-ended feedback column in the DataFrame."""
    lower_map = {col.lower(): col for col in df.columns}
    for candidate in TEXT_COLUMN_CANDIDATES:
        if candidate in lower_map:
            return lower_map[candidate]

    # Fallback: pick the non-identifying string column with highest average length
    best_col = None
    best_len = -1.0
    for col in df.columns:
        if col.lower() in IDENTIFYING_COLUMNS or col.lower() in ID_COLUMN_CANDIDATES:
            continue
        series = df[col].dropna().astype(str)
        if series.empty:
            continue
        avg_len = series.str.len().mean()
        if avg_len > best_len:
            best_len = avg_len
            best_col = col

    if best_col is None:
        raise ValueError("Could not detect a feedback text column in the uploaded file.")
    return best_col


def detect_id_column(df: pd.DataFrame) -> str | None:
    """Find a neutral response ID column if present."""
    lower_map = {col.lower(): col for col in df.columns}
    for candidate in ID_COLUMN_CANDIDATES:
        if candidate in lower_map:
            return lower_map[candidate]
    return None


def ingest_dataframe(
    df: pd.DataFrame,
    survey_status: str = "closed",
    text_column: str | None = None,
) -> tuple[list[RawSurveyResponse], list[str]]:
    """Strip identifying columns and return neutral RawSurveyResponse objects."""
    verify_survey_closed(survey_status)

    if df.empty:
        raise ValueError("The uploaded survey dataset is empty.")

    resolved_text_col = text_column or detect_text_column(df)
    id_col = detect_id_column(df)

    stripped_columns = [
        col for col in df.columns if col.lower() in IDENTIFYING_COLUMNS and col != resolved_text_col
    ]

    responses: list[RawSurveyResponse] = []
    for idx, row in df.iterrows():
        raw_text = row.get(resolved_text_col, "")
        text = "" if pd.isna(raw_text) else str(raw_text).strip()
        if not text:
            continue

        if id_col and not pd.isna(row.get(id_col)):
            resp_id = str(row[id_col]).strip()
        else:
            resp_id = f"RESP-{len(responses) + 1:03d}"

        submitted_at = ""
        for ts_col in ("submitted_at", "timestamp"):
            if ts_col in df.columns and not pd.isna(row.get(ts_col)):
                submitted_at = str(row[ts_col]).strip()
                break

        responses.append(
            RawSurveyResponse(
                response_id=resp_id,
                response_text=text,
                submitted_at=submitted_at,
                raw_metadata={
                    col: "" if pd.isna(row[col]) else str(row[col])
                    for col in stripped_columns
                },
            )
        )

    if not responses:
        raise ValueError("No non-empty feedback responses were found in the dataset.")

    return responses, stripped_columns
