# Case Study 164: Live Presentation Script & Workflow Demo Guide

**Project Title:** AI-Powered Survey Response Summarizer  
**Institution:** ITM Skills University — B.Tech CSE (Second Year)  
**Subject:** AI and Prompt Engineering  
**Presentation Deck:** [Case_Study_164_Presentation.pptx](../outputs/Case_Study_164_Presentation.pptx)  

---

## Part 1: Slide-by-Slide Speaker Script (10 Slides — ~6–7 Minutes)

### Slide 1: Title Slide
> *"Good morning everyone. Today I am presenting **Case Study 164: AI-Powered Survey Response Summarizer**, developed for **AI and Prompt Engineering** at **ITM Skills University**. Our project addresses a common university challenge: how to summarize hundreds of open-ended semester feedback comments while strictly protecting student identity and flagging urgent safety concerns."*

### Slide 2: Problem Introduction
> *"At the end of every semester, universities collect open-ended student feedback using Google Forms. While numeric ratings are easy to average, text comments contain the real reasons behind student satisfaction or frustration. Reading hundreds of rows manually takes weeks, risks human bias, and exposes identifying columns like student names, emails, roll numbers, and IP addresses."*

### Slide 3: Why This Problem Matters
> *"This problem matters for four reasons: First, **student trust**—students only give honest feedback when they know their identity is protected. Second, **no quote attribution**—individual comments must never be traced back to a student. Third, **duty of care**—urgent issues like ragging, mental-health distress, or lab safety hazards cannot wait weeks in a spreadsheet. Fourth, **accuracy**—leadership needs exact counts, not guessed AI summaries."*

### Slide 4: Proposed AI Solution
> *"To solve this, we built a 6-stage privacy-preserving pipeline and a beginner-friendly **Streamlit dashboard**. Key features include a **post-closure gate** that blocks analysis until the survey is closed, **two-layer anonymization**, classification into **7 predefined themes**, a **restricted safety escalation queue**, and a mandatory **human verification gate** before any report is shared. Everything runs with free, open-source tools—with an offline rule-based engine by default and an optional free-tier Google Gemini API mode."*

### Slide 5: System Workflow (10 Steps)
> *"Here is our 10-step operational workflow. Steps 1 and 2 handle Google Forms collection and enforce that analysis only runs after survey closure. Steps 3 and 4 strip identifying columns and redact in-text PII. Steps 5, 6, and 7 process the anonymized text, group it into our 7 predefined themes, and compute exact counts and summaries. Step 8 routes urgent safety concerns to a restricted queue. Finally, Steps 9 and 10 generate the management report and require human sign-off before sharing."*

### Slide 6: Two-Layer Anonymization Process
> *"Privacy is enforced in two layers before any analysis happens. In Layer 1, our ingestion module strips 6 identifying columns: `student_name`, `email`, `roll_number`, `phone_number`, `ip_address`, and `submitted_at`. In Layer 2, our regex anonymizer scans inside the free-text comments and replaces self-disclosed identities with placeholders like `[REDACTED_NAME]` and `[REDACTED_ID]`. On our 60-response dataset, this stripped 6 columns and redacted 10 in-text PII tokens."*

### Slide 7: AI Prompt Engineering
> *"We engineered two structured prompts in `prompts/`. The first prompt handles anonymization and safety screening without guessing student identities. The second prompt maps anonymized responses strictly into our 7 predefined themes, enforces exact count consistency, prohibits unsupported assumptions, and requires qualitative limitations. Importantly, all counts and percentages are computed deterministically in Python and Pandas so the AI cannot hallucinate numbers."*

### Slide 8: Synthetic Dataset & Verified Analysis
> *"We created a realistic synthetic dataset of **60 fictional student responses** in both CSV and Excel formats covering positive, negative, mixed, and neutral tones. Across the 7 themes, `Teaching Quality` and `Curriculum and Syllabus` each accounted for 11 responses (18.3%), `Infrastructure and Facilities` 10 (16.7%), `Examination and Evaluation` 9 (15.0%), `Placement and Career Support` 8 (13.3%), `Other Suggestions` 7 (11.7%), and `Student Support Services` 4 (6.7%)."*

### Slide 9: Streamlit Dashboard & Key Results
> *"From the 60 responses, Teaching Quality and Curriculum received predominantly positive feedback for interactive demos and industry-aligned case studies. Infrastructure skewed negative due to Block B Wi-Fi issues and Classroom 304 AC maintenance. Crucially, our safety detector flagged 3 urgent responses: exposed electrical wires in Lab 2 (`HIGH`), a self-harm mental-health distress note (`CRITICAL`), and a Hostel 2 ragging complaint (`HIGH`)—each routed separately from faculty summaries."*

### Slide 10: Conclusion & Future Scope
> *"In conclusion, Case Study 164 delivers all four mandatory deliverables, a working Streamlit dashboard, a 60-response dataset, an 18-section academic report, and a 10-slide presentation. For future scope, we can connect directly to the Google Forms API using institutional OAuth credentials, add multilingual feedback support, and track semester-over-semester trends for IQAC audits. Now, I will show you a live walkthrough of the workflow."*

---

## Part 2: Live Workflow & Streamlit Dashboard Demo Script (~3–4 Minutes)

### Step 0: Start the Dashboard (Before or During Demo)
Run in terminal from `/Users/shubhammane/ai-tools-project`:
```bash
streamlit run app.py
```

### Step 1: Explain the Sidebar & Post-Closure Gate
- **Action:** Point to the left sidebar (`Survey Status: closed`, `Analysis Engine: Offline Rule-Based Analyzer`).
- **Say:** *"First, notice the post-closure gate. If I switch Survey Status to `open`, the system blocks analysis so partial responses cannot be inspected prematurely. Also, we clearly note that automatic Google Forms webhooks require institutional OAuth credentials, so in this demo an administrator uploads the exported CSV or Excel file."*

### Step 2: Upload / Load the 60-Response Dataset & Preview Raw Data
- **Action:** Click **Load 60-Response Sample** (or upload `data/synthetic_responses.xlsx`), then expand **2. Preview Raw Uploaded Data**.
- **Say:** *"Here is the raw export with 60 fictional responses and identifying columns like `student_name`, `email`, `roll_number`, and `ip_address`. Notice the warning banner telling the administrator these columns will be stripped automatically."*

### Step 3: Run Privacy-Preserving Analysis
- **Action:** Click **Run Privacy-Preserving Analysis**.
- **Say:** *"With one click, the 6-stage pipeline runs: it strips 6 identifying columns, redacts 10 in-text PII tokens, classifies all 60 responses into the 7 predefined themes, and flags 3 urgent safety concerns."*

### Step 4: Walk Through the 5 Dashboard Tabs
1. **Tab 1 — `📊 Charts & Counts`:**  
   *"Here are the interactive Plotly charts showing the exact counts and percentages across all 7 themes, plus the sentiment breakdown (`25 Positive, 16 Negative, 2 Mixed, 17 Neutral`)."*
2. **Tab 2 — `📝 Theme Summaries`:**  
   *"Each theme has an unbiased summary grounded in the actual counts, positive and negative observations, representative anonymized excerpts, and an explicit list of qualitative limitations at the bottom."*
3. **Tab 3 — `🔒 Anonymization & Excerpts`:**  
   *"Individual anonymized comments are kept strictly separate from aggregate findings. Notice `RESP-001` now reads `I am [REDACTED_NAME] ([REDACTED_ID])`—zero student identity remains."*
4. **Tab 4 — `🚨 Safety Escalations`:**  
   *"The 3 urgent safety flags (`RESP-029`, `RESP-052`, `RESP-053`) are isolated here with severity badges (`CRITICAL` / `HIGH`) and institutional escalation actions for Counseling, Anti-Ragging/ICC, or Campus Maintenance—never mixed into general faculty reports."*
5. **Tab 5 — `✅ Human Review & Export`:**  
   *"Before exporting, an IQAC Coordinator or Dean must verify all checklist items and enter their name. Only then do the Download buttons unlock for Markdown, JSON, and anonymized CSV reports."*

---

## Part 3: Evaluator Viva / Q&A Preparation

1. **Q: Why didn't you require a paid OpenAI API key?**  
   *A: To keep the project 100% free, reproducible, and accessible, our default analyzer uses a deterministic Python rule-based engine, while also supporting an optional free-tier Google Gemini API key.*
2. **Q: How do you prevent AI hallucinations in response counts?**  
   *A: Counts, percentages, and sentiment totals are calculated deterministically by Python/Pandas, never generated by an LLM. Every count in our report and slides matches the 60-response dataset exactly.*
3. **Q: What happens if a student writes their name or phone number inside the comment box?**  
   *A: Layer 2 (`anonymizer.py`) uses regular expressions to redact self-disclosed names, roll numbers, emails, phone numbers, and IP addresses into `[REDACTED_*]` tokens before any summary is generated.*
4. **Q: Why are safety-flagged comments separated from faculty summaries?**  
   *A: Ragging, harassment, or self-harm disclosures require confidential handling by authorized institutional committees (Anti-Ragging Cell, ICC, Counseling Cell) rather than general circulation.*
