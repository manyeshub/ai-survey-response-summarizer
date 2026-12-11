# Deliverable 1: Survey Analysis Workflow

**Project Title:** AI-Powered Survey Response Summarizer  
**Case Study Number:** 164  
**Institution:** ITM Skills University (B.Tech CSE — AI and Prompt Engineering)

---

## 1. End-to-End 10-Step Workflow

1. **Student Feedback Collection through Google Forms**  
   At the end of each semester, students submit open-ended feedback through an institutional Google Form covering teaching, curriculum, infrastructure, exams, placements, and support services.

2. **Automatic Triggering After Survey Closure**  
   Analysis is blocked while the survey is still open (`survey_status != "closed"`). Once the form closes (e.g., via Google Apps Script webhook or administrator export after the deadline), the workflow triggers on the finalized export. *(Note: In the standalone demonstration, the administrator uploads the exported CSV/Excel file and confirms survey closure to run the pipeline without requiring external cloud credentials.)*

3. **Data Cleaning and Anonymization (Column Stripping)**  
   The ingestion module loads the CSV/Excel file using Pandas, validates non-empty responses, and immediately strips direct identifying columns (`student_name`, `email`, `roll_number`, `phone_number`, `ip_address`, `submitted_at`, `student_id`), assigning neutral response IDs (`RESP-001` to `RESP-060`).

4. **Removal of Names, Emails, Phone Numbers, and Identifying Information (In-Text PII)**  
   Free-text comments often contain self-disclosed identities (e.g., *"I am Aarav Deshmukh, roll no 25CSE001"* or *"Reach me at..."*). Pattern-based redaction replaces names (`[REDACTED_NAME]`), roll/student IDs (`[REDACTED_ID]`), emails (`[REDACTED_EMAIL]`), phone numbers (`[REDACTED_PHONE]`), and IP addresses (`[REDACTED_IP]`).

5. **AI-Based / Rule-Based Feedback Processing**  
   Only the anonymized text is passed to the analyzer. By default, a transparent, zero-cost local rule-based keyword and sentiment engine processes every response. Optionally, a free-tier Google Gemini API key can be supplied for LLM-assisted classification.

6. **Grouping Feedback into 7 Predefined Themes**  
   Every response is mapped to exactly one predefined institutional theme:
   1. Teaching Quality
   2. Curriculum and Syllabus
   3. Infrastructure and Facilities
   4. Examination and Evaluation
   5. Placement and Career Support
   6. Student Support Services
   7. Other Suggestions

7. **Generating Theme-Wise Summaries**  
   The system computes exact counts, percentage shares, sentiment breakdowns (`Positive`, `Negative`, `Mixed`, `Neutral`), grounded observations, common student concerns, and up to 3 representative anonymized excerpts per theme—strictly separated from individual student records.

8. **Detecting Urgent Safety Concerns**  
   A dedicated safety detector scans anonymized responses for critical indicators (self-harm/mental health crisis, physical violence/threats, ragging/harassment, or severe campus hazards). Flagged items are routed to a restricted escalation queue (`safety_escalations.json`) for authorized institutional cells and excluded from general faculty summaries.

9. **Generating a Final Management Report**  
   The pipeline produces a clean, non-technical management report (Markdown, JSON, and interactive Streamlit dashboard) including qualitative interpretation limitations so administrators do not over-generalize small sample counts.

10. **Human Verification Before Sharing**  
    A mandatory human-in-the-loop review gate (`review_record.json`) requires an authorized coordinator (e.g., IQAC Coordinator / Dean) to verify the Privacy & Interpretation Quality Checklist before exporting or circulating the report.

---

## 2. Visual Workflow Diagram

![Survey Analysis Workflow Diagram](workflow_diagram.png)

```mermaid
flowchart TD
    S1["1. Google Forms Feedback Collection"] --> S2["2. Post-Closure Trigger Gate (survey_status == closed)"]
    S2 --> S3["3. Data Cleaning & Identifying Column Stripping"]
    S3 --> S4["4. In-Text PII Redaction (Names, Emails, Phones, IDs, IPs)"]
    S4 --> S5["5. AI / Rule-Based Feedback Processing"]
    S5 --> S6["6. Group into 7 Predefined Themes"]
    S5 --> S8["8. Urgent Safety Concern Detection"]
    S6 --> S7["7. Theme-Wise Counts, Summaries & Anonymized Excerpts"]
    S8 -->|"Restricted Route"| ESC["Authorized Institutional Escalation Queue"]
    S7 --> S9["9. Final Management Report + Limitations"]
    S9 --> S10["10. Human Verification & Approval Gate"]
    S10 -->|"Approved"| OUT["Shareable Anonymized Institutional Report"]
```
