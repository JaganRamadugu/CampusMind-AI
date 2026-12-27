# CampusMind AI — Local Academic Syllabus Assistant

CampusMind AI is a **fully local Retrieval-Augmented Generation (RAG)** assistant for querying university academic syllabi, paired with an **audited 25-university comparative research workbook**. Built on the **JNTU Kakinada B.Tech Artificial Intelligence & Data Science (R23)** curriculum (`144` PDF pages), it answers student questions using hybrid lexical + semantic retrieval, local embeddings (`all-MiniLM-L6-v2`), a local LLM (`qwen3:1.7b` via Ollama), and a Streamlit web interface with page-level citations.

---

## 1. Problem Statement

University curriculum and regulation PDFs are dense, multi-page documents (`144` pages) containing nested course-structure tables, credit breakdowns (`L-T-P-C`), elective groups (`PE-I` through `PE-V`), lab experiments, and unit-wise syllabi. Standard keyword search misses paraphrased concepts, while naive semantic chunking often fails on exact semester/elective headings (e.g., `III Year I Semester` vs. `IV Year I Semester`) or splits table rows across chunks. CampusMind AI solves this locally without sending any data to cloud APIs.

---

## 2. Key Features

- **Hybrid Retrieval Engine (`core/rag_pipeline.py`):** Combines an in-memory IDF-weighted lexical/structural page index with ChromaDB semantic search (`TOP_K = 5`).
- **Syllabus-Aware Context Formatting:** Hoists bottom-anchored course banners onto `[PDF Page N | ...]` headers, aligns `[Row N]` course-structure table rows, orders multi-page context in ascending PDF page order, and suppresses cross-subject distractors.
- **Grounded Answers & Refusal Guardrails:** Instructs `qwen3:1.7b` to isolate facts per page, preserve `L-T-P-C` credits, cite `[PDF Page N]`, and refuse unanswerable questions when evidence is absent from the PDF.
- **Streamlit Web UI (`app/app.py`):** Includes Light/Dark theme switching, live Ollama and ChromaDB status checks, suggested prompts, `[PDF Page N]` citation pills, and expandable source text cards.
- **Reproducible Evaluation & Research:** Includes a 25-question benchmark (`10 easy`, `10 hard`, `5 unanswerable`), automated regression/unit tests, and a Phase 2 audited 25-university Excel workbook.

---

## 3. Architecture & Technology Stack

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for full Mermaid diagrams of both the **Document Ingestion Pipeline** and the **Runtime Hybrid RAG Pipeline**.

- **Frontend:** Streamlit (`app/app.py`, `app/components/backend.py`, `app/components/styles.py`)
- **PDF Extraction & Chunking:** PyMuPDF (`scripts/extract_pdf.py`), overlapping character chunker (`scripts/chunk_text.py`, `CHUNK_SIZE=900`, `CHUNK_OVERLAP=150`)
- **Embeddings & Vector Store:** `sentence-transformers/all-MiniLM-L6-v2` (CPU) + ChromaDB (`vectorstore/chroma_db/`, `campusmind_documents` collection, `390` chunks)
- **Local LLM:** Ollama (`http://localhost:11434/api/chat`) running `qwen3:1.7b` (`temperature=0.1`)

---

## 4. Installation (Windows PowerShell)

### Prerequisites
- **Python 3.11**
- **Ollama** installed locally ([ollama.com/download](https://ollama.com/download))

### 1. Clone & Create Virtual Environment
Run from the repository root (`CampusMind-AI`):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

*(Optional: copy `.env.example` to `.env` if overriding local defaults.)*

### 2. Local Model Setup (Ollama + Qwen3 1.7B)

Start Ollama in a terminal (if not already running as a Windows service) and pull `qwen3:1.7b`:

```powershell
ollama serve
```

In a second PowerShell window:

```powershell
ollama pull qwen3:1.7b
Invoke-RestMethod http://localhost:11434/api/tags
```

---

## 5. Source PDF & Ingestion Pipeline

### Public Source PDF
- Place the public JNTU Kakinada B.Tech AI & Data Science (R23) curriculum PDF at `data/raw/aids_curriculum.pdf` (already included in `data/raw/`). See [data/README.md](data/README.md) for details.

### Extract, Chunk, Embed, and Index
Run these three commands in order to (re)build `data/processed/` and `vectorstore/chroma_db/`:

```powershell
.\venv\Scripts\python.exe scripts/extract_pdf.py
.\venv\Scripts\python.exe scripts/chunk_text.py
.\venv\Scripts\python.exe scripts/embed_store.py
```

---

## 6. Running the Streamlit Application

With Ollama running and `vectorstore/chroma_db/` indexed:

```powershell
.\venv\Scripts\streamlit.exe run app/app.py
```

Open the local URL printed by Streamlit (typically `http://localhost:8501`), confirm **Ollama** and **ChromaDB** show `Ready` in the sidebar, ask a question (e.g., `"In which semester is Generative AI offered?"`), and inspect the `[PDF Page N]` citation pills and expandable **View Retrieved Sources** cards.

---

## 7. Evaluation & Verification

See [docs/EVALUATION.md](docs/EVALUATION.md) and [evaluation/METRICS_SUMMARY.md](evaluation/METRICS_SUMMARY.md) for full methodology and failure analysis.

### Run Non-LLM Regression & Infrastructure Tests
```powershell
.\venv\Scripts\python.exe -m evaluation.test_retrieval_regression
.\venv\Scripts\python.exe -m evaluation.test_answer_quality
```

### Run Retrieval-Only or Full Evaluation
```powershell
.\venv\Scripts\python.exe -m evaluation.evaluate
```
*(Pass `--generate-answers` to run full Qwen3 1.7B generation across all dataset questions.)*

### Measure Single-Inference Latency & Peak Python RAM
```powershell
.\venv\Scripts\python.exe scripts/measure_ram.py --question "In which semester is Generative AI offered?"
```

### Evaluation Results & Limitations Summary

Evaluated on the **25-question benchmark** (`evaluation/dataset/questions.json`: `10 easy`, `10 hard`, `5 unanswerable`):

| Metric | Result | Notes |
| :--- | :---: | :--- |
| **Retrieval Hit Rate@5** (`20Q` Answerable) | **`100.0%`** (`1.000`) | Improved from `85.0%` (`0.850`) semantic baseline |
| **Retrieval MRR** (`20Q` Answerable) | **`1.0000`** | Improved from `0.6125` semantic baseline (`0` regressions) |
| **Answerable Accuracy (Weighted, `20Q`)** | **`85.0%`** (`17.0 / 20`) | `15` full (`1.0`), `4` partial (`0.5`), `1` wrong (`0.0`) |
| **Unanswerable Refusal Rate (`5Q` Live)** | **`100.0%`** (`5 / 5`) | Live `qwen3:1.7b` tests on `Q26`–`Q30` (`0` hallucinations) |
| **Hallucination Frequency (`25Q` Evaluated)** | **`16.0%`** (`4 / 25`) | `Q05, Q17, Q20, Q25` (`20.0%` on `20Q` answerable-only) |
| **Inline Answer Citation Accuracy (`20Q`)** | **`25.0%`** (`5 / 20`) | Pipeline `retrieved_pages` metadata was `100%` accurate, but `qwen3:1.7b` omitted inline page numbers on `14` answers and cited footer page `170` on `Q25` |
| **Peak Python RSS (Single Inference)** | **`612.85 MB`** | Measured via `scripts/measure_ram.py` (page `116`, `4.5412 s` total); excludes separate Ollama server process |

**Disclosures:** Full post-fix 50-generation LLM evaluation (`--generate-answers`) was not rerun; `20Q` answerable metrics come from structured review of saved `evaluation/results_v3/hybrid_results.json` outputs, `5Q` unanswerable metrics come from live `qwen3:1.7b` refusal runs, and `evaluation/results/answer_review.csv` (`n=0`) remains unpopulated.

---

## 8. University Research Component

- **[research/CampusMind_University_Research.xlsx](research/CampusMind_University_Research.xlsx):** Phase 2 audited comparative evaluation of **25 Indian private and deemed-to-be universities** offering B.Tech AI & ML / AI & DS programmes across 6 sheets (`University_Master`, `Evaluation`, `Placement_Data`, `Fees_Data`, `Sources`, `Methodology`), with `0` Excel formula errors.
- **[research/CampusMind_Phase2_Audit_Report.md](research/CampusMind_Phase2_Audit_Report.md):** Documents tuition escalation models, separated NIRF derived ratios vs. self-reported placement percentages, and verified deep-URL evidence.

---

## 9. Privacy & Local Processing

CampusMind AI processes all PDFs, embeddings, vector queries, and LLM generations **100% locally** on your machine. No student queries, syllabus documents, or telemetry are sent to external cloud LLM APIs.

---

## 10. Future Improvements

- **Deterministic Table Parser:** Extract course-structure pages (`1`, `2`, `48`, `49`, `116`, `117`, `144`) into structured JSON tables to eliminate `Q20`-style elective-row swaps and `Q05`-style category leakage.
- **Post-Generation Citation Verifier:** Automatically strip invalid page numbers (e.g., printed footer `170` in `Q25`) and append verified `[PDF Page N]` citations from `selected_sources`.
- **Automated Unanswerable Suite:** Integrate `Q26`–`Q30` refusal assertions directly into `evaluation/evaluate.py` and `evaluation/metrics.py`.

---

## Documentation Index
- [FINAL_SUBMISSION_REPORT.md](FINAL_SUBMISSION_REPORT.md) — Complete project submission report
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — System & ingestion Mermaid architecture diagrams
- [docs/EVALUATION.md](docs/EVALUATION.md) — Evaluation framework CLI & metrics reference
- [docs/TOOLS_AND_WORK_LOG.md](docs/TOOLS_AND_WORK_LOG.md) — Tools used, work completed, and Week 1 roadmap
- [evaluation/METRICS_SUMMARY.md](evaluation/METRICS_SUMMARY.md) — Detailed metrics & 3 worst failures
