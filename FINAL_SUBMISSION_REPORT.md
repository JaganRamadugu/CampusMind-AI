# CampusMind AI — Final Submission Report

**Date:** December 27, 2026  
**Project Root:** `CampusMind-AI`  
**Scope:** Local Hybrid RAG Academic Syllabus Assistant (JNTU Kakinada R23 B.Tech AI & Data Science) + Phase 2 Audited 25-University Research Workbook

---

## 1. System Architecture & Knowledge Base

CampusMind AI is a fully local Retrieval-Augmented Generation (RAG) assistant built for the **JNTU Kakinada B.Tech Artificial Intelligence & Data Science (R23)** curriculum (`data/raw/aids_curriculum.pdf`):

- **Document Ingestion & Indexing:** `144` extracted PDF pages (`252,679` characters in `data/processed/pages.jsonl`, verified via `data/processed/extraction_report.json`) chunked into `390` semantic chunks (`data/processed/chunks.jsonl`) and indexed in ChromaDB (`vectorstore/chroma_db/`, collection `campusmind_documents`) using `sentence-transformers/all-MiniLM-L6-v2`.
- **Hybrid Retrieval (`core/rag_pipeline.py`):** Combines full-page keyword matching and semantic chunk retrieval (`TOP_K = 5`), with page-header banner hoisting, course-structure table row alignment, ascending PDF page context ordering, and distractor suppression.
- **Local LLM Generation:** Uses `qwen3:1.7b` via local Ollama (`http://localhost:11434/api/chat`) with strict `[PDF Page N]` citation and page-isolation prompt guardrails.
- **Frontend (`app/app.py`):** Streamlit web application with Light/Dark theme switcher, live Ollama & ChromaDB status indicators, suggested questions, citation pills, and expandable source cards, backed by `app/components/backend.py` and `app/components/styles.py`.

---

## 2. Evaluation Results & Verification Summary

> [!IMPORTANT]
> **Evaluation Scope Disclosure:** Full post-fix LLM answer generation (`python -m evaluation.evaluate --generate-answers`) was **not** rerun. Post-fix validation combines the preserved retrieval and generation outputs (`evaluation/results_v2/`, `evaluation/results_v3/`), automated regression and infrastructure unit tests (`8/8` + `5/5`), manual review of the `20` answerable questions in [evaluation/FINAL_EVALUATION.xlsx](file:///c:/Users/rjaga/OneDrive/Documents/PROJECTS/CampusMind-AI/evaluation/FINAL_EVALUATION.xlsx), five targeted live answerable checks (`Q02`, `Q15`, `Q17`, `Q18`, `Q25`), and five live local `qwen3:1.7b` refusal tests on all `5` unanswerable questions (`Q26`–`Q30`). Peak RAM usage was not recorded during the saved benchmark runs; a single-inference measurement via [scripts/measure_ram.py](file:///c:/Users/rjaga/OneDrive/Documents/PROJECTS/CampusMind-AI/scripts/measure_ram.py) recorded `612.85 MB` peak Python RSS (excluding the separate Ollama server process), and `evaluation/results/answer_review.csv` (`n=0`) remains unpopulated.

### 2.0 Dataset & Reviewed Answer / Refusal Metrics

- **Dataset (`evaluation/dataset/questions.json`):** Exactly **`25` questions** — **`10` easy**, **`10` hard**, and **`5` unanswerable** (`Q26`–`Q30`, verified absent from the `144`-page PDF).
- **20-Question Answerable Subset (`Q01`–`Q07, Q09, Q11, Q12, Q14, Q15, Q17–Q22, Q24, Q25`) — Retrieval (Baseline → Improved `results_v3/`):**
  - `Hit Rate@5`: `0.850 → 1.000` (`+0.150`), `Precision@5`: `0.210 → 0.280` (`+0.070`), `MRR`: `0.6125 → 1.0000` (`+0.3875`), `Avg Retrieval Time`: `0.0589s → 0.0360s`, `Avg Total Time`: `20.6425s → 21.1183s`.
- **Reviewed Answerable Metrics (`20` Answerable Questions in `evaluation/FINAL_EVALUATION.xlsx` & `evaluation/METRICS_SUMMARY.md`):**
  - **Answerable Accuracy (Weighted):** **`85.0%`** (`17.0 / 20`; `15` full `1.0`, `4` partial `0.5`, `1` wrong `0.0`).
  - **Strict Full-Credit Accuracy:** **`75.0%`** (`15 / 20`).
  - **Inline Answer Citation Accuracy:** **`25.0%`** (`5 / 20` valid inline `PDF Page N` citations; `14` omitted inline page numbers; `1` wrong/footer page `170` on `Q25`), while pipeline `retrieved_pages` metadata was `100%` accurate (`20 / 20`).
- **Unanswerable Refusal Performance (`5` Live `qwen3:1.7b` Tests on `Q26`–`Q30`):**
  - **Refusal Rate:** **`100.0%`** (`5 / 5` correctly refused using PDF evidence; `0` hallucinations; avg retrieval `0.0359 s`, avg total `12.5251 s`: `Q26: 9.15s`, `Q27: 12.44s`, `Q28: 13.15s`, `Q29: 20.52s`, `Q30: 7.37s`).
- **Hallucination Frequency (`25` Evaluated Questions):** **`16.0%`** (`4 / 25`: `Q05, Q17, Q20, Q25`; denominator = all `25` evaluated questions; `4 / 20 = 20.0%` on answerable-only).
- **Peak RAM Usage (Single Inference):** **`612.85 MB`** peak Python RSS measured via [scripts/measure_ram.py](file:///c:/Users/rjaga/OneDrive/Documents/PROJECTS/CampusMind-AI/scripts/measure_ram.py) on one live inference (retrieved page `116`, retrieval `0.0610 s`, generation `4.4802 s`, total `4.5412 s`); Python RSS excludes the separate Ollama server process.
- **Three Worst Failures:** Documented in [evaluation/METRICS_SUMMARY.md](file:///c:/Users/rjaga/OneDrive/Documents/PROJECTS/CampusMind-AI/evaluation/METRICS_SUMMARY.md) (`Q20` wrong elective row, `Q25` printed footer page `170`, and baseline semantic misses on `Q01`/`Q05` + `Q05` category leakage).

### 2.1 Preserved 25-Question Benchmark Metrics

All benchmark evaluations use `evaluation/dataset/questions.json` (25 verified questions, `TOP_K = 5`, page-level deduplicated metrics).

| Benchmark Run | Mode | Hit Rate@5 (Base → Hybrid) | Precision@5 (Base → Hybrid) | MRR (Base → Hybrid) | MRR Win / Loss / Tie | Avg Retrieval Latency | Avg Generation Latency |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Original (`evaluation/results/retrieval_only/`)** | `retrieval_only` | `0.88 → 1.00` (`+0.12`) | `0.208 → 0.216` (`+0.008`) | `0.65 → 0.9233` (`+0.2733`) | `12 / 3 / 10` | `0.0166s → 0.0513s` | — |
| **Original (`evaluation/results/`)** | `full_with_generation` | `0.88 → 1.00` (`+0.12`) | `0.208 → 0.216` (`+0.008`) | `0.65 → 0.9233` (`+0.2733`) | `12 / 3 / 10` | `0.0543s → 0.0596s` | `20.581s → 16.0188s` |
| **Improved (`evaluation/results_v2/`)** | Saved benchmark | `0.88 → 1.00` (`+0.12`) | `0.208 → 0.264` (`+0.056`) | `0.65 → 1.00` (`+0.35`) | `13 / 0 / 12` | `0.0339s → 0.0319s` | `20.5029s → 16.8987s` |
| **Latest Saved (`evaluation/results_v3/`)** | Saved benchmark | `0.88 → 1.00` (`+0.12`) | `0.208 → 0.264` (`+0.056`) | `0.65 → 1.00` (`+0.35`) | `13 / 0 / 12` | `0.0362s → 0.0372s` | `24.7135s → 22.033s` |

Key retrieval improvement from original to post-fix (`results/` → `results_v2/` & `results_v3/`):
- **Hybrid MRR** improved from `0.9233` to **`1.0000`** (every question's first relevant page ranked #1).
- **Hybrid Precision@5** improved from `0.216` to **`0.264`**.
- **MRR Regressions** dropped from `3` to **`0`** (`13` improved, `0` regressed, `12` tied vs. semantic baseline).

### 2.2 Automated Regression & Answer-Quality Infrastructure Tests

Both non-LLM test suites were executed and passed in full:

- `python -m evaluation.test_retrieval_regression`: **8 / 8 passed** (`0.255s`) — verifies multi-page retrieval and source schema/deduplication on `Q02`, `Q03`, `Q15`, `Q17`, `Q18`, `Q19`, `Q24`, and `Q25`.
- `python -m evaluation.test_answer_quality`: **5 / 5 passed** (`0.177s`) — verifies bottom-anchored course banner hoisting (pages `53`, `65`, `68`, `129`, `139`), course-structure table row alignment and `Credits` header reconstruction (pages `48`, `49`, `116`), ascending PDF page ordering (`Q17`, `Q18`, `Q25`), distractor suppression (`Q12`, `Q14`, `Q24`), and core system prompt guardrails.

### 2.3 Targeted Live Qwen3 1.7B Generation Checks (`Q02`, `Q15`, `Q17`, `Q18`, `Q25`)

Observed in `evaluation/results_v3/hybrid_results.json` (Hybrid RAG with `qwen3:1.7b`):

| ID | Retrieved Pages | MRR | Gen Latency | Verified Live Answer Highlights |
| :---: | :--- | :---: | :---: | :--- |
| **Q02** | `[49, 48, 46]` | `1.0` | `32.79s` | Correctly reports **23 credits** for III Year I Sem (PDF Page 48), **23 credits** for III Year II Sem (PDF Page 49), and the mandatory **08-week industry internship/mini project** summer activity (PDF Page 49). |
| **Q15** | `[40, 39, 23]` | `1.0` | `42.26s` | Lists all 5 NumPy operation groups (Creating, Shape/Reshaping, Expanding/Squeezing, Indexing/Slicing, Stacking/Concatenating) and all 4 loan-prediction preprocessing techniques (Feature Scaling, Feature Standardization, Label Encoding, One Hot Encoding). |
| **Q17** | `[65, 68]` | `1.0` | `69.48s` | Identifies Star, Snowflake, and Fact Constellation schemas (DWDM Lab) and R visualization datasets (`VADeaths`, `Air Quality`, `Iris`, `Air Passengers`, `Diamonds`, `HairEyeColor`, `Mtcars`) plus `Leaflet`, `Maps`, and `Correlogram` (Data Visualization Lab). |
| **Q18** | `[49, 48]` | `1.0` | `29.96s` | Accurately enumerates all 4 **Professional Elective-I** subjects (OOAD, Soft Computing, IoT, EDA with Python) and all 5 **Professional Elective-II** subjects (CNS, OS, Recommender Systems, Computer Vision, Automata Theory & Compiler Design). |
| **Q25** | `[116, 139]` | `1.0` | `20.40s` | Extracts all 5 Prompt Engineering course objectives, **Skill Enhancement Course** category, and **`L=0, T=1, P=2, Credits=2`** credit structure. |

---

## 3. Phase 2 Audited University Research Workbook

- **Workbook:** [CampusMind_University_Research.xlsx](file:///c:/Users/rjaga/OneDrive/Documents/PROJECTS/CampusMind-AI/research/CampusMind_University_Research.xlsx) (6 sheets: `University_Master`, `Evaluation`, `Placement_Data`, `Fees_Data`, `Sources`, `Methodology`; backup preserved at [CampusMind_University_Research_BACKUP_Phase1.xlsx](file:///c:/Users/rjaga/OneDrive/Documents/PROJECTS/CampusMind-AI/research/CampusMind_University_Research_BACKUP_Phase1.xlsx)).
- **Audit Report:** [CampusMind_Phase2_Audit_Report.md](file:///c:/Users/rjaga/OneDrive/Documents/PROJECTS/CampusMind-AI/research/CampusMind_Phase2_Audit_Report.md) — documents the 5 fee models, separated NIRF derived ratios vs. self-reported placement percentages, 6 evidence-backed score adjustments, and `0` Excel COM formula errors.
- **Final Workbook Note Corrections Applied:**
  - `Evaluation!M27` (U19 Manipal University Jaipur): Aligned justification text from Phase 1's `INR 19.48L` to `INR 18.04L AY 2025-26 4-year tuition (2026-27 cohort INR 19.48L)`.
  - `Fees_Data!M24` (U17 BIT Mesra): Aligned the `Scholarships:` suffix to the AY 2025-26 batch PDF (`INR 1,53,000`–`2,02,500/sem`, `INR 95,000` one-time), noting `2026-27` separately.
  - `Fees_Data!M26` (U19 Manipal University Jaipur): Updated first-year academic payment note to `INR 4,76,000` for AY 2025-26 (`2026-27 cohort INR 5,12,000`).
  - `Fees_Data!M32` (U25 Chitkara University): Corrected ETS/CAS note from `~INR 25,000` to `INR 50,000 (INR 25,000 ETS Sem I + INR 25,000 CAS Sem II)`.

---

## 4. Frontend & Submission Deliverables Check

All core, frontend, data, evaluation, and research deliverables were verified present and valid:

- **Syntax & Import Checks:** `python -m py_compile app\app.py app\components\backend.py app\components\styles.py core\rag_pipeline.py` passed with exit code `0`.
- **Frontend Prerequisites:** `check_backend_prerequisites()` returned `[]` (no issues), and `load_document_metadata()` loaded `144` pages / `252,679` characters from `data/processed/extraction_report.json`.
- **Deliverables Present (`0` missing):**
  - Data & Vector Store: `data/raw/aids_curriculum.pdf`, `data/processed/pages.jsonl`, `data/processed/chunks.jsonl`, `data/processed/extraction_report.json`, `vectorstore/chroma_db/chroma.sqlite3`
  - RAG & Frontend: `core/rag_pipeline.py`, `app/app.py`, `app/components/backend.py`, `app/components/styles.py`
  - Evaluation: `evaluation/dataset/questions.json` (`25` questions: `10 easy`, `10 hard`, `5 unanswerable`), `evaluation/FINAL_EVALUATION.xlsx`, `evaluation/METRICS_SUMMARY.md`, `evaluation/results/*`, `evaluation/results_v2/*`, `evaluation/results_v3/*`, `evaluation/test_retrieval_regression.py`, `evaluation/test_answer_quality.py`
  - Research & Reports: `research/CampusMind_University_Research.xlsx`, `research/CampusMind_University_Research_BACKUP_Phase1.xlsx`, `research/CampusMind_Phase2_Audit_Report.md`, `README.md`, `docs/ARCHITECTURE.md`, `docs/EVALUATION.md`, `docs/TOOLS_AND_WORK_LOG.md`, `FINAL_SUBMISSION_REPORT.md`, `scripts/measure_ram.py`

---

## 5. Submission Instructions

1. Verify `.\venv\Scripts\python.exe -m evaluation.test_retrieval_regression` and `.\venv\Scripts\python.exe -m evaluation.test_answer_quality` pass.
2. Start Ollama (`ollama serve`), ensure `qwen3:1.7b` is pulled (`ollama pull qwen3:1.7b`), and optionally run `.\venv\Scripts\python.exe scripts/measure_ram.py` to record peak Python RAM.
3. Launch the UI with `.\venv\Scripts\streamlit.exe run app/app.py` to verify interactive Q&A and `[PDF Page N]` citations.
4. Submit the repository including `README.md`, `FINAL_SUBMISSION_REPORT.md`, `TOOLS_AND_WORK_LOG.md`, `evaluation/FINAL_EVALUATION.xlsx`, `evaluation/METRICS_SUMMARY.md`, `evaluation/dataset/questions.json`, and `research/CampusMind_University_Research.xlsx`.
