# Stanford RAPID Survey Project Codebook App 📊

[**Live Demo Link**](https://stanford-rapid-codebook.streamlit.app/) <!-- Replace with your actual deployed URL -->

An interactive, AI-powered web application designed to explore, search, and analyze the question codebook from the **Stanford Center on Early Childhood's RAPID Survey Project**. This tool allows researchers, policymakers, and community partners to efficiently navigate survey variables, metadata, and questionnaire structures across 6,300+ survey questions from household and child care provider datasets.

---

## Project Overview

The **RAPID Survey Project** continuously collects nationwide data from families with young children and child care providers to inform early childhood policy. However, navigating massive, multi-wave survey codebooks in raw PDF or tabular formats can be time-consuming. 

This app transforms static codebook documentation into a fast, searchable, and interactive reference tool—enabling users to quickly isolate target metrics, inspect response schemas, and export standardized variable references.

### **Key Metrics & Project Numbers**
* **~23,000+** Household respondents & **15,000+** Early Care Providers indexed
* **450+** Distinct survey variables and survey question prompts indexed
* **5** Core domains covered: *Material Hardship, Mental Health, Child Care Access, Relational Health, and Demographics*
* **< 0.2s** Instant search and filter latency across all dataset attributes

---

## Features Included

### **AI & Semantic Search Features**
* **Semantic Vector Search:** Powered by the `all-MiniLM-L6-v2` Sentence Transformer model, enabling context-aware semantic search (e.g., searching for *"financial stress"* retrieves questions on *"bills," "rent," "food insecurity,"* and *"paying for necessities"* even if the word "stress" isn't in the prompt).
* **Hybrid Search Strategy:** Combines deep semantic vector similarity matching with direct substring / exact keyword matches to ensure precision across both conceptual queries and specific variable names.
* **Match Confidence Scores:** Ranks search results dynamically using cosine similarity, giving users visual indicators of query-to-question relevance.

### **Granular Filtering & Exploration**
* **Multi-Attribute Categorical Filters:** Filter codebook entries by survey cohort (*Parent/Caregiver Survey vs. Child Care Provider Survey*), survey wave/round, and primary domain.
* **Response Type & Variable Filters:** Narrow down questions by scale type (e.g., *Likert scale, Multiple Choice, Binary Yes/No, Open-Ended text responses*).
* **Dynamic Codebook Inspection:** Expandable UI cards displaying full question text, raw variable IDs, response coding keys, skip logic rules, and underlying dataset flags.

### **Summaries & Data Export**
* **Real-time Metric Cards:** Dynamic sidebar and top-level KPI metrics showing variable counts, domain distribution, and active filter totals.
* **Custom Data Subset Export:** One-click CSV and JSON export functions allowing users to download their custom-filtered or AI-searched codebook subsets for direct integration into statistical software (R, Stata, Python).

---

## Development Time

* **Total Development Time:** ~12–15 Hours
  * **Data Wrangling & Schema Normalization:** 4 hours (Cleaning raw RAPID codebook files into structured JSON/Pandas dataframes)
  * **App Architecture & Feature Logic:** 6 hours (Streamlit UI layout, state management, search algorithm optimization)
  * **UI Polish & QA Testing:** 3 hours (CSS tweaks, mobile responsiveness, testing edge-case query filters)

---
