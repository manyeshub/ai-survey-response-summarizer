# Case Study No. 164: AI-Powered Survey Response Summarizer

**University:** ITM Skills University  
**Course:** B.Tech CSE (Second Year)  
**Subject:** AI and Prompt Engineering  

---

## Problem Statement

A university receives open-ended student feedback after each semester. This project implements a privacy-preserving workflow and interactive Streamlit dashboard that strips personal identifiers, detects urgent safety concerns, groups feedback into seven predefined themes, generates anonymized summaries, and enforces a human review gate before sharing results.

---

## Mandatory Deliverables & Project Files

| Deliverable / Requirement | File Path |
| :--- | :--- |
| **Deliverable 1: Survey Analysis Workflow + Diagram** | [docs/deliverable_1_workflow.md](docs/deliverable_1_workflow.md) & [docs/workflow_diagram.png](docs/workflow_diagram.png) |
| **Deliverable 2: Anonymization & Theme-Analysis Prompts** | [prompts/anonymization_prompt.md](prompts/anonymization_prompt.md), [prompts/theme_analysis_prompt.md](prompts/theme_analysis_prompt.md) & [docs/deliverable_2_prompts.md](docs/deliverable_2_prompts.md) |
| **Deliverable 3: Synthetic Dataset (60 Responses) & Summary** | [data/synthetic_responses.csv](data/synthetic_responses.csv), [data/synthetic_responses.xlsx](data/synthetic_responses.xlsx) & [docs/deliverable_3_dataset_summary.md](docs/deliverable_3_dataset_summary.md) |
| **Deliverable 4: Privacy & Interpretation Quality Checklist** | [docs/deliverable_4_privacy_checklist.md](docs/deliverable_4_privacy_checklist.md) |
| **Working Demonstration (Streamlit Dashboard)** | [app.py](app.py) |
| **Academic Project Report (18 Sections)** | [docs/academic_project_report.md](docs/academic_project_report.md) & [outputs/Case_Study_164_Academic_Report.docx](outputs/Case_Study_164_Academic_Report.docx) |
| **Presentation (10 Slides)** | [outputs/Case_Study_164_Presentation.pptx](outputs/Case_Study_164_Presentation.pptx) |
| **Live Presentation & Demo Script** | [docs/presentation_script_and_live_demo.md](docs/presentation_script_and_live_demo.md) & [outputs/Case_Study_164_Presentation_Script.pdf](outputs/Case_Study_164_Presentation_Script.pdf) |

---

## Predefined Themes

1. Teaching Quality
2. Curriculum and Syllabus
3. Infrastructure and Facilities
4. Examination and Evaluation
5. Placement and Career Support
6. Student Support Services
7. Other Suggestions

---

## How to Run Step by Step

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Launch the Streamlit Administrator Dashboard
```bash
streamlit run app.py
```
Then open the local URL shown in your terminal (usually `http://localhost:8501`).  
Inside the dashboard you can:
1. Upload a `.csv` or `.xlsx` survey export (or click **Load 60-Response Sample**).
2. Preview raw feedback and verify the post-closure gate (`closed`).
3. Run anonymization and theme analysis (using the free offline Rule-Based Analyzer by default, or an optional free-tier Google Gemini API key).
4. Explore interactive Plotly charts, theme-wise summaries, anonymized excerpts, and the restricted **Safety Escalations** tab.
5. Complete the **Human Verification** checklist and export `.md`, `.json`, or `.csv` reports.

### Step 3: Run the Pipeline via Command Line (Optional)
```bash
PYTHONPATH=src python3 -m survey_summarizer.cli \
  --input data/synthetic_responses.csv \
  --survey-status closed \
  --closed-at 2026-12-10T23:59:00 \
  --output-dir outputs \
  --approve-as "Dr. A. Kulkarni (IQAC Coordinator)"
```

### Step 4: Run Automated Tests
```bash
PYTHONPATH=src pytest -v
```

---

## External Integration Limitation Note
Direct automatic webhooks from Google Forms require institutional Google Workspace OAuth credentials. In this standalone academic demonstration, the administrator exports closed Google Form responses as CSV or Excel and uploads them into the Streamlit dashboard, where the post-closure gate enforces that `survey_status == "closed"`.
