# Deliverable 2: Anonymization and Theme-Analysis Prompt Design

This document consolidates the two-stage prompt engineering architecture used in **Case Study 164: AI-Powered Survey Response Summarizer**:

1. **Stage 1 — Anonymization & Safety Screening Prompt:** See [anonymization_prompt.md](../prompts/anonymization_prompt.md).
2. **Stage 2 — Theme Classification & Unbiased Summarization Prompt:** See [theme_analysis_prompt.md](../prompts/theme_analysis_prompt.md).

## Why Two-Stage Prompting?
- **Privacy by Design:** Personal identifiers are stripped *before* any qualitative summarization prompt sees the text.
- **Hallucination Control:** Separating classification/counting from prose summarization prevents the LLM from inventing counts or merging safety-critical complaints into general teaching summaries.
- **Predefined 7-Theme Taxonomy:** Forces consistent categorization across semesters (`Teaching Quality`, `Curriculum and Syllabus`, `Infrastructure and Facilities`, `Examination and Evaluation`, `Placement and Career Support`, `Student Support Services`, `Other Suggestions`).
