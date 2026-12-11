# Deliverable 3: Synthetic Survey Response Set & Verified Summary

**Dataset Files:**
- CSV: [synthetic_responses.csv](../data/synthetic_responses.csv)
- Excel: [synthetic_responses.xlsx](../data/synthetic_responses.xlsx)
- Generated Report: [sample_summary_report.md](../outputs/sample_summary_report.md)

---

## 1. Synthetic Dataset Design
- **Total Fictional Responses:** 60 (`RESP-001` through `RESP-060`)
- **Columns Included in Raw Export:** `response_id`, `student_name`, `email`, `roll_number`, `phone_number`, `ip_address`, `submitted_at`, `course_code`, `response_text`
- **Privacy Guarantee:** All names, `example.edu` emails, `25CSE001`–`25CSE060` roll numbers, `98000000xx` phone numbers, and `10.10.x.x` IPs are 100% fictional.
- **Diversity:** Includes short 1-sentence remarks, detailed multi-sentence comments, positive praise, constructive criticism, neutral notes, 10 embedded in-text PII tokens, and 3 urgent safety/welfare escalations.

---

## 2. Verified Analysis Results (Actual Computed Output)

- **Total Responses Analyzed:** `60`
- **Identifying Columns Stripped:** `6` (`student_name`, `email`, `roll_number`, `phone_number`, `ip_address`, `submitted_at`)
- **In-Text PII Redactions Applied:** `10` (`name`: 5, `student_id`: 2, `email`: 1, `phone`: 1, `ip_address`: 1)
- **Urgent Safety Flags Detected:** `3` (`RESP-029`, `RESP-052`, `RESP-053`)

### Theme-Wise Counts, Percentages, and Sentiment Distribution

| Theme | Response Count | Percentage | Positive | Negative | Mixed | Neutral |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Teaching Quality | 11 | 18.3% | 8 | 2 | 0 | 1 |
| Curriculum and Syllabus | 11 | 18.3% | 7 | 1 | 2 | 1 |
| Infrastructure and Facilities | 10 | 16.7% | 3 | 5 | 0 | 2 |
| Examination and Evaluation | 9 | 15.0% | 4 | 4 | 0 | 1 |
| Placement and Career Support | 8 | 13.3% | 2 | 1 | 0 | 5 |
| Student Support Services | 4 | 6.7% | 0 | 2 | 0 | 2 |
| Other Suggestions | 7 | 11.7% | 1 | 1 | 0 | 5 |
| **Total** | **60** | **100.0%** | **25** | **16** | **2** | **17** |

---

## 3. Key Observations & Common Student Concerns

1. **Teaching Quality (11 responses — 18.3%):** Predominantly positive (8 Positive, 2 Negative, 1 Neutral). Students appreciated interactive demos and approachable doubt-clearing hours, while negative remarks highlighted rushed lecture pace and reading directly from slides.
2. **Curriculum and Syllabus (11 responses — 18.3%):** Mostly positive (7 Positive, 1 Negative, 2 Mixed, 1 Neutral). Students valued industry-aligned Prompt Engineering case studies, but requested fewer legacy topics, less overlap with Semester I, and more hands-on coding/lab hours.
3. **Infrastructure and Facilities (10 responses — 16.7%):** Skews negative (3 Positive, 5 Negative, 2 Neutral). While the new AI lab workstations and library quiet zones were praised, students reported unstable Block B/hostel Wi-Fi, broken AC/seating in Classroom 304, dim projectors, and an urgent electrical hazard in Lab 2 (`RESP-029`).
4. **Examination and Evaluation (9 responses — 15.0%):** Evenly split (4 Positive, 4 Negative, 1 Neutral). Smooth quiz scheduling and transparent lab rubrics were praised, whereas delayed internal marks, unclear group-project grading, and clustered assignment deadlines drew criticism.
5. **Placement and Career Support (8 responses — 13.3%):** (2 Positive, 1 Negative, 5 Neutral). Resume workshops and alumni mock interviews were appreciated; students requested earlier DSA/aptitude prep in 2nd year and more core software/AI recruiters.
6. **Student Support Services (4 responses — 6.7%):** (0 Positive, 2 Negative, 2 Neutral). Helpdesk politeness and academic advising were noted, while slow document turnaround, irregular evening buses, and two critical welfare/ragging flags (`RESP-052`, `RESP-053`) require immediate institutional action.
7. **Other Suggestions (7 responses — 11.7%):** (1 Positive, 1 Negative, 5 Neutral). Requests centered on inter-college AI hackathons, weekend peer coding clubs, and a centralized event calendar.

---

## 4. Representative Anonymized Excerpts

- **Teaching Quality:** `[RESP-001] I am [REDACTED_NAME] ([REDACTED_ID]). The faculty explained neural networks with great clarity and used interactive classroom demos.`
- **Curriculum and Syllabus:** `[RESP-014] The curriculum still includes outdated topics from legacy systems instead of current cloud and AI workflows.`
- **Infrastructure and Facilities:** `[RESP-024] The new AI computer lab workstations are clean, fast, and well-maintained.`
- **Examination and Evaluation:** `[RESP-033] Internal assessment marks were delayed by almost four weeks, leaving no time to review before end-sem exams.`
- **Placement and Career Support:** `[RESP-042] Placement cell conducted useful resume review workshops and mock interview sessions.`
- **Student Support Services:** `[RESP-050] The student helpdesk staff were polite and helped resolve my scholarship paperwork smoothly.`
- **Other Suggestions:** `[RESP-056] Please organize an inter-college AI hackathon and more peer coding clubs on weekends.`

---

## 5. Limitations of the Analysis

- Self-selected survey respondents may not represent the entire student cohort.
- Each comment is mapped to one primary theme, even when a student mentions multiple topics.
- Short or neutral comments carry limited context and should not be over-interpreted.
- Keyword/rule-based sentiment labels are indicative patterns rather than formal psychometric scores.
- Urgent safety-flagged responses (`RESP-029`, `RESP-052`, `RESP-053`) are routed separately to authorized institutional committees and excluded from public faculty excerpts.
