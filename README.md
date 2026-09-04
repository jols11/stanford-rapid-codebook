# Stanford RAPID Survey Project Codebook App 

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

Home Screen 
<img width="1422" height="881" alt="Screenshot 2026-09-04 at 3 36 42 PM" src="https://github.com/user-attachments/assets/21966ed8-2471-497e-a075-803c38e7d353" />

Browse by Question Domain 
<img width="1388" height="807" alt="Screenshot 2026-09-04 at 3 39 02 PM" src="https://github.com/user-attachments/assets/ee7fabb5-0be8-49be-a88b-316f760b71e7" />

Results Page Sample 
<img width="1361" height="805" alt="Screenshot 2026-09-04 at 3 39 28 PM" src="https://github.com/user-attachments/assets/35978b6c-69a2-41c3-991b-e881685c87d6" />

Advanced Search & Filtering 
<img width="1400" height="852" alt="Screenshot 2026-09-04 at 3 40 32 PM" src="https://github.com/user-attachments/assets/2efe703d-3704-4671-9ba5-f51544dae486" />

Conversational Semantic Search Feature Sample 
<img width="1334" height="713" alt="Screenshot 2026-09-04 at 4 39 36 PM" src="https://github.com/user-attachments/assets/c232e3bb-210c-486e-8988-151f7589d76f" />

Related Questions Lookup Feature Sample 
<img width="1351" height="702" alt="Screenshot 2026-09-04 at 4 41 55 PM" src="https://github.com/user-attachments/assets/2a28813a-8e6f-43c4-a206-c1cec9a4c9a9" />

Follow Up Question Tracker 
<img width="1364" height="751" alt="Screenshot 2026-09-04 at 4 44 43 PM" src="https://github.com/user-attachments/assets/48d2da2b-5b0a-43f3-a19f-43594724cd76" />

