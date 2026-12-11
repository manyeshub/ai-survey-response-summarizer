# AI-Powered Survey Response Summarizer — Academic Project Report

**Case Study Number:** 164  
**Subject:** AI and Prompt Engineering  
**Course:** B.Tech CSE (Second Year)  
**University:** ITM Skills University  
**Academic Year:** 2026–2027  

---

## 1. Cover Page
- **Project Title:** AI-Powered Survey Response Summarizer
- **Case Study No.:** 164
- **Subject:** AI and Prompt Engineering
- **Program:** B.Tech in Computer Science and Engineering (B.Tech CSE)
- **Institution:** ITM Skills University

---

## 2. Project Introduction
Universities collect thousands of open-ended student feedback comments at the end of every semester through online survey tools such as Google Forms. While numerical ratings are easy to aggregate, open-ended text comments contain the richest insights about teaching quality, syllabus relevance, campus infrastructure, examinations, placements, and student welfare. Manually reading, anonymizing, and summarizing hundreds of comments takes weeks and is prone to human bias or accidental exposure of student identities. This project presents an **AI-Powered Survey Response Summarizer** that processes post-closure survey exports, strips personal identifiers, detects urgent safety issues, groups feedback into seven predefined academic themes, and enforces human verification before sharing.

---

## 3. Problem Statement
A university receives open-ended student feedback after each semester. The institution needs a structured workflow that groups themes and summarizes feedback while protecting student identity, keeping individual comments separate from aggregate interpretations, and flagging urgent threats or safety issues through institutional procedures.

---

## 4. Project Objectives
1. Trigger the analysis workflow strictly after survey closure and strip identifying fields wherever possible.
2. Group feedback into seven predefined institutional themes and generate anonymized, unbiased summaries.
3. Keep individual comments separate from aggregate interpretations so no quote can be traced back to a student.
4. Detect and flag threats, harassment, ragging, or acute mental-health/safety issues for authorized institutional escalation.
5. Enforce a mandatory human review gate before any report is shared.

---

## 5. Existing System
In the traditional manual workflow:
- Survey exports (CSV/Excel) contain names, emails, roll numbers, and timestamps alongside comments.
- Faculty or administrative staff read spreadsheets manually, which risks bias and breaches student anonymity.
- Urgent safety or ragging complaints buried inside long spreadsheets can be overlooked for weeks.
- There is no standardized checklist to prevent misleading generalizations from small sample counts.

---

## 6. Proposed System
The proposed **AI-Powered Survey Response Summarizer** provides a six-stage privacy-preserving pipeline and a beginner-friendly Streamlit dashboard:
- **Post-Closure Gate:** Blocks analysis while `survey_status` is open.
- **Two-Layer Anonymization:** Strips identifying columns (`student_name`, `email`, `roll_number`, `phone_number`, `ip_address`, `submitted_at`) and redacts in-text PII (`[REDACTED_NAME]`, `[REDACTED_ID]`, `[REDACTED_EMAIL]`, `[REDACTED_PHONE]`, `[REDACTED_IP]`).
- **Safety Escalation Queue:** Flags critical safety/welfare responses separately from faculty summaries.
- **Grounded Theme Analysis:** Classifies feedback into 7 predefined themes with exact Python-computed counts and percentages (offline rule-based engine by default, with optional free-tier Google Gemini API support).
- **Human Review Gate:** Requires an authorized reviewer (e.g., IQAC Coordinator) to check all 5 core verification gates before exporting.

---

## 7. System Architecture
The system is organized into modular Python components under `src/survey_summarizer/` and a Streamlit UI (`app.py`):
- `ingestion.py`: Post-closure check, CSV/Excel loading via Pandas, and identifying column stripping.
- `anonymizer.py`: Regular-expression redaction of in-text personal identifiers.
- `safety_detector.py`: Rule-based screening for self-harm, violence, ragging/harassment, and campus hazards.
- `analyzer.py`: Theme classification, sentiment scoring, exact count/percentage calculation, and optional Gemini API integration.
- `reviewer.py`: Human-in-the-loop verification record (`review_record.json`).
- `pipeline.py` & `app.py`: End-to-end orchestration, report export (Markdown/JSON/CSV), and interactive Plotly visualizations.

---

## 8. Workflow Diagram
The 10-step operational workflow—from Google Forms collection to human-verified report sharing—is shown below:

![Survey Analysis Workflow Diagram](workflow_diagram.png)

*(Note on Google Forms Automation: Direct automatic webhooks from Google Forms require institutional Google Workspace OAuth credentials. In this academic demonstration, the administrator exports the closed Google Form responses as CSV or Excel and uploads the file into the Streamlit dashboard, where the post-closure gate enforces that the survey is marked `closed`.)*

---

## 9. Tools and Technologies
All tools used in this project are free, open-source, and beginner-friendly for second-year B.Tech CSE students:
- **Python 3.10+**: Core programming language.
- **Pandas & OpenPyXL**: CSV and Excel dataset loading, cleaning, and column stripping.
- **Streamlit**: Interactive, non-technical web dashboard for university administrators.
- **Plotly & Matplotlib**: Interactive and static charts for theme distribution and sentiment breakdown.
- **Google Gemini API (`google-genai`, optional free tier)** & **Rule-Based Analyzer (default)**: Zero-cost feedback classification without mandatory paid APIs.
- **Pytest**: Automated unit and end-to-end verification testing.

---

## 10. Dataset Description
A realistic synthetic dataset of **60 fictional student feedback responses** (`RESP-001` to `RESP-060`) was created in both CSV (`data/synthetic_responses.csv`) and Excel (`data/synthetic_responses.xlsx`) formats. Each row contains 9 columns: `response_id`, `student_name`, `email`, `roll_number`, `phone_number`, `ip_address`, `submitted_at`, `course_code`, and `response_text`. The responses include positive, negative, mixed, and neutral tones across varied sentence lengths, 10 embedded in-text PII instances, and 3 urgent safety/welfare scenarios.

---

## 11. Anonymization Methodology
Anonymization occurs in two layers before any theme analysis:
1. **Column-Level Stripping:** `student_name`, `email`, `roll_number`, `phone_number`, `ip_address`, and `submitted_at` (6 identifying columns) are removed immediately upon ingestion.
2. **In-Text PII Redaction:** Free-text comments are scanned for self-disclosed names, faculty names, roll/student IDs, emails, phone numbers, and IP addresses. On the 60-response synthetic dataset, **10 in-text PII tokens** were redacted (`5` names, `2` student IDs, `1` email, `1` phone number, and `1` IP address).

---

## 12. AI Prompt Design
Two structured prompts were engineered (stored in `prompts/`):
- **Anonymization & Safety Screening Prompt (`anonymization_prompt.md`):** Instructs the model to replace PII with standardized tokens (`[REDACTED_NAME]`, `[REDACTED_ID]`, etc.) and flag explicit safety crises without guessing identities.
- **Theme Classification & Unbiased Summarization Prompt (`theme_analysis_prompt.md`):** Constrains the model to the 7 predefined themes, enforces exact count consistency, prohibits unsupported assumptions, separates individual quotes from aggregate findings, and requires qualitative limitations.

---

## 13. Theme Analysis
All 60 responses were categorized into the 7 predefined themes:
1. **Teaching Quality** — 11 responses (18.3%)
2. **Curriculum and Syllabus** — 11 responses (18.3%)
3. **Infrastructure and Facilities** — 10 responses (16.7%)
4. **Examination and Evaluation** — 9 responses (15.0%)
5. **Placement and Career Support** — 8 responses (13.3%)
6. **Student Support Services** — 4 responses (6.7%)
7. **Other Suggestions** — 7 responses (11.7%)

---

## 14. Results and Observations
- **Total Responses Analyzed:** 60 (100.0% categorized)
- **Overall Sentiment:** 25 Positive, 16 Negative, 2 Mixed, 17 Neutral
- **Key Positive Findings:** Strong appreciation for interactive demos and doubt-clearing in Teaching Quality (8/11 positive), industry-aligned Prompt Engineering case studies in Curriculum (7/11 positive), and upgraded AI lab workstations.
- **Key Concerns:** Unstable campus/hostel Wi-Fi and broken classroom AC/projectors in Infrastructure (5/10 negative); delayed internal marks and clustered assignment deadlines in Examinations (4/9 negative); and demand for earlier DSA/aptitude prep in Placements.
- **Urgent Safety Escalations (3 Flagged):**
  - `RESP-029` (**HIGH** — Physical Campus Safety Hazard: exposed wires & short circuit in Lab 2).
  - `RESP-052` (**CRITICAL** — Self-Harm / Acute Mental Health Crisis).
  - `RESP-053` (**HIGH** — Harassment / Ragging in Hostel 2).

![Theme Distribution Chart](../outputs/charts/theme_distribution.png)

![Sentiment by Theme Chart](../outputs/charts/sentiment_by_theme.png)

---

## 15. Privacy and Security Measures
- Raw identifying columns are never passed to the AI prompt or exported in summary reports.
- Individual anonymized responses (`separated_individual_comments.json`) are stored separately from aggregate theme summaries (`sample_summary_report.md`).
- Safety-critical comments (`safety_escalations.json`) are excluded from general faculty excerpts and routed only to authorized institutional committees (Counseling Cell, Anti-Ragging/ICC, Campus Maintenance).
- A mandatory 11-domain Privacy & Quality Checklist (`deliverable_4_privacy_checklist.md`) and human sign-off (`review_record.json`) govern report release.

---

## 16. Limitations
1. Qualitative survey responses reflect self-selected participants rather than the entire student body.
2. Each comment is mapped to one primary theme, even when multiple topics are mentioned.
3. Short or neutral comments provide limited context and should not be over-interpreted.
4. Rule-based sentiment scores are indicative patterns, not formal psychometric measures.
5. Automatic Google Forms webhook integration requires institutional OAuth credentials; manual CSV/Excel upload is used in the standalone demo.

---

## 17. Future Scope
- Direct Google Forms API / Google Apps Script webhook integration using institutional service accounts.
- Support for multilingual feedback (Hindi, Marathi, and regional code-mixed comments).
- Multi-label theme classification for long responses that span two or more themes.
- Semester-over-semester trend dashboards for IQAC accreditation audits.

---

## 18. Conclusion
Case Study 164 demonstrates that universities can transform unstructured, end-of-semester student feedback into actionable institutional insights without compromising student privacy. By combining two-layer PII anonymization, deterministic count verification, separate safety escalation routing, a 7-theme taxonomy, and a mandatory human review gate inside an accessible Streamlit dashboard, the system provides a practical, ethical, and reproducible solution for academic quality assurance.
