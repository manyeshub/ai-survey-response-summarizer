"""Case Study 164: Streamlit Dashboard for University Administrators."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# Ensure src/ is importable when running `streamlit run app.py`
SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from survey_summarizer.ingestion import detect_text_column, load_dataframe  # noqa: E402
from survey_summarizer.pipeline import render_markdown_report, run_pipeline  # noqa: E402
from survey_summarizer.reviewer import DEFAULT_CHECKLIST_ITEMS  # noqa: E402

SAMPLE_CSV = Path(__file__).resolve().parent / "data" / "synthetic_responses.csv"

st.set_page_config(
    page_title="AI Survey Response Summarizer | Case Study 164",
    page_icon="🎓",
    layout="wide",
)

st.title("🎓 AI-Powered Survey Response Summarizer")
st.caption(
    "Case Study 164 | ITM Skills University (B.Tech CSE) — "
    "Privacy-Preserving Semester Feedback Analysis Dashboard"
)

# Sidebar controls
with st.sidebar:
    st.header("⚙️ Workflow Controls")
    survey_status = st.selectbox(
        "1. Survey Status (Post-Closure Gate)",
        options=["closed", "open"],
        index=0,
        help="Analysis is only permitted after the survey has closed.",
    )
    closed_at = st.text_input("Survey Closed Timestamp", value="2026-12-10T23:59:00")

    st.divider()
    st.subheader("🤖 Analysis Engine")
    analysis_choice = st.radio(
        "Select Processing Mode",
        options=[
            "Offline Rule-Based Analyzer (Free, No API)",
            "Google Gemini API (Optional Free Key)",
        ],
        index=0,
    )
    gemini_key = ""
    if "Gemini" in analysis_choice:
        gemini_key = st.text_input(
            "Enter Gemini API Key",
            type="password",
            help="Only anonymized text is sent. Falls back to offline analyzer if empty or invalid.",
        )

    st.divider()
    st.info(
        "**Google Forms Note:** Direct Google Forms auto-sync requires institutional OAuth "
        "credentials. In this standalone demo, export your Google Form responses as CSV/Excel "
        "after closure and upload below."
    )

# Step 1: Upload or load sample dataset
st.subheader("1. Upload Student Feedback (CSV or Excel)")
col_u1, col_u2 = st.columns([3, 1])
with col_u1:
    uploaded_file = st.file_uploader(
        "Upload exported Google Form responses (.csv, .xlsx, .xls)",
        type=["csv", "xlsx", "xls"],
    )
with col_u2:
    st.write("")
    st.write("")
    use_sample = st.button("Load 60-Response Sample", use_container_width=True)

if uploaded_file is not None:
    st.session_state["loaded_df"] = load_dataframe(uploaded_file, filename=uploaded_file.name)
    st.session_state["source_name"] = uploaded_file.name
elif use_sample or "loaded_df" not in st.session_state:
    if SAMPLE_CSV.exists():
        st.session_state["loaded_df"] = load_dataframe(SAMPLE_CSV)
        st.session_state["source_name"] = "synthetic_responses.csv (Built-in Sample)"

df: pd.DataFrame | None = st.session_state.get("loaded_df")

if df is not None:
    st.success(f"Loaded **{st.session_state.get('source_name')}** — {len(df)} rows, {len(df.columns)} columns.")

    with st.expander(f"2. Preview Raw Uploaded Data (All {len(df)} Rows Before Anonymization)", expanded=False):
        st.warning(
            "Identifying columns (`student_name`, `email`, `roll_number`, `phone_number`, "
            "`ip_address`, `submitted_at`) will be stripped automatically before analysis."
        )
        st.dataframe(df, use_container_width=True, height=340)

    detected_col = detect_text_column(df)
    text_col = st.selectbox(
        "Confirm Feedback Text Column",
        options=list(df.columns),
        index=list(df.columns).index(detected_col),
    )

    if survey_status != "closed":
        st.error(
            "🚫 Analysis blocked: Survey status is currently **open**. "
            "Change Survey Status to **closed** in the sidebar to trigger post-closure analysis."
        )
        st.stop()

    if st.button("🚀 Run Privacy-Preserving Analysis", type="primary"):
        result = run_pipeline(
            source=df,
            survey_status=survey_status,
            closed_at=closed_at,
            text_column=text_col,
            gemini_api_key=gemini_key or None,
            approved=False,
        )
        st.session_state["pipeline_result"] = result

result = st.session_state.get("pipeline_result")

if result is not None:
    st.divider()
    st.subheader("3. Executive Overview & Privacy Metrics")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Responses Analyzed", result.total_responses)
    m2.metric("Identifying Columns Stripped", len(result.stripped_columns))
    m3.metric("In-Text PII Redactions", result.total_pii_redactions)
    m4.metric("Urgent Safety Flags", len(result.safety_flags))

    st.caption(f"**Processing Mode:** {result.analysis_mode}")

    tab_overview, tab_themes, tab_anon, tab_safety, tab_export = st.tabs(
        [
            "📊 Charts & Counts",
            "📝 Theme Summaries",
            "🔒 Anonymization & Excerpts",
            "🚨 Safety Escalations",
            "✅ Human Review & Export",
        ]
    )

    with tab_overview:
        summary_df = pd.DataFrame(
            [
                {
                    "Theme": ts.theme,
                    "Count": ts.count,
                    "Percentage (%)": ts.percentage,
                    "Positive": ts.sentiment_breakdown["Positive"],
                    "Negative": ts.sentiment_breakdown["Negative"],
                    "Mixed": ts.sentiment_breakdown["Mixed"],
                    "Neutral": ts.sentiment_breakdown["Neutral"],
                }
                for ts in result.theme_summaries
            ]
        )

        c1, c2 = st.columns(2)
        with c1:
            fig_bar = px.bar(
                summary_df,
                x="Count",
                y="Theme",
                orientation="h",
                text="Percentage (%)",
                title="Theme-Wise Response Distribution",
                color="Theme",
            )
            fig_bar.update_layout(showlegend=False, yaxis={"categoryorder": "total ascending"})
            st.plotly_chart(fig_bar, use_container_width=True)

        with c2:
            sent_melted = summary_df.melt(
                id_vars=["Theme"],
                value_vars=["Positive", "Negative", "Mixed", "Neutral"],
                var_name="Sentiment",
                value_name="Responses",
            )
            fig_sent = px.bar(
                sent_melted,
                x="Responses",
                y="Theme",
                color="Sentiment",
                orientation="h",
                title="Sentiment Breakdown by Theme",
                color_discrete_map={
                    "Positive": "#10B981",
                    "Negative": "#EF4444",
                    "Mixed": "#F59E0B",
                    "Neutral": "#94A3B8",
                },
            )
            st.plotly_chart(fig_sent, use_container_width=True)

        st.dataframe(summary_df, use_container_width=True, hide_index=True)

    with tab_themes:
        for ts in result.theme_summaries:
            with st.expander(f"{ts.theme} — {ts.count} responses ({ts.percentage:.1f}%)", expanded=True):
                st.write(ts.summary_text)
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown("**Positive Observations**")
                    if ts.positive_observations:
                        for obs in ts.positive_observations:
                            st.success(obs)
                    else:
                        st.caption("No positive observations recorded in this theme.")
                with col_b:
                    st.markdown("**Negative / Improvement Observations**")
                    if ts.negative_observations:
                        for obs in ts.negative_observations:
                            st.warning(obs)
                    else:
                        st.caption("No negative observations recorded in this theme.")

                if ts.representative_excerpts:
                    st.markdown("**Representative Anonymized Excerpts**")
                    for ex in ts.representative_excerpts:
                        st.info(ex)

        st.subheader("Limitations of Qualitative Interpretation")
        for lim in result.limitations:
            st.markdown(f"- {lim}")

    with tab_anon:
        st.info(
            "Individual anonymized responses are kept strictly separate from aggregate "
            "institutional summaries. All student names, emails, phone numbers, roll numbers, "
            "and IP addresses have been removed."
        )
        anon_df = pd.DataFrame(
            [
                {
                    "Response ID": r.response_id,
                    "Assigned Theme": r.theme,
                    "Sentiment": r.sentiment,
                    "Safety Flagged": "Yes" if r.safety_flagged else "No",
                    "Anonymized Feedback": r.anonymized_text,
                }
                for r in result.anonymized_responses
            ]
        )
        st.dataframe(anon_df, use_container_width=True, hide_index=True)

    with tab_safety:
        st.warning(
            "**Restricted Access Notice:** Urgent safety, ragging, mental-health, and campus "
            "hazard responses are routed here for authorized institutional committees and excluded "
            "from general faculty circulation."
        )
        if not result.safety_flags:
            st.success("No urgent safety concerns detected in this batch.")
        else:
            for sf in result.safety_flags:
                st.error(
                    f"**[{sf.severity}] {sf.category}** — `{sf.response_id}`\n\n"
                    f"**Excerpt:** {sf.anonymized_excerpt}\n\n"
                    f"**Matched Indicators:** {', '.join(sf.matched_indicators)}\n\n"
                    f"**Recommended Action:** {sf.recommended_action}"
                )

    with tab_export:
        st.subheader("Human Verification Gate (Mandatory Before Sharing)")
        reviewer_name = st.text_input("Reviewer Name", value="Dr. A. Kulkarni")
        reviewer_role = st.text_input("Reviewer Role", value="IQAC Coordinator")

        checks: dict[str, bool] = {}
        for key, label in DEFAULT_CHECKLIST_ITEMS.items():
            checks[key] = st.checkbox(label, value=True, key=f"chk_{key}")

        all_checked = all(checks.values())
        if all_checked and reviewer_name.strip():
            result.review_record.approved = True
            result.review_record.reviewer_name = reviewer_name.strip()
            result.review_record.reviewer_role = reviewer_role.strip()
            result.review_record.checklist_verified = checks
            st.success("Report verified and approved for institutional sharing.")
        else:
            result.review_record.approved = False
            st.warning("Complete all checklist items and enter reviewer name to approve.")

        md_report = render_markdown_report(result)
        json_report = json.dumps(
            {
                "total_responses": result.total_responses,
                "analysis_mode": result.analysis_mode,
                "total_pii_redactions": result.total_pii_redactions,
                "theme_summaries": [
                    {
                        "theme": ts.theme,
                        "count": ts.count,
                        "percentage": ts.percentage,
                        "sentiment_breakdown": ts.sentiment_breakdown,
                        "summary_text": ts.summary_text,
                    }
                    for ts in result.theme_summaries
                ],
                "safety_flag_count": len(result.safety_flags),
                "approved": result.review_record.approved,
                "reviewer": result.review_record.reviewer_name,
            },
            indent=2,
        )
        anon_csv = pd.DataFrame(
            [
                {
                    "response_id": r.response_id,
                    "theme": r.theme,
                    "sentiment": r.sentiment,
                    "anonymized_text": r.anonymized_text,
                }
                for r in result.anonymized_responses
            ]
        ).to_csv(index=False)

        dl1, dl2, dl3 = st.columns(3)
        dl1.download_button(
            "⬇️ Download Report (.md)",
            data=md_report,
            file_name="survey_summary_report.md",
            mime="text/markdown",
            disabled=not result.review_record.approved,
        )
        dl2.download_button(
            "⬇️ Download Summary (.json)",
            data=json_report,
            file_name="survey_summary_report.json",
            mime="application/json",
            disabled=not result.review_record.approved,
        )
        dl3.download_button(
            "⬇️ Download Anonymized Data (.csv)",
            data=anon_csv,
            file_name="anonymized_responses.csv",
            mime="text/csv",
            disabled=not result.review_record.approved,
        )
