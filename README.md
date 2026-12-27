# CampusMind AI — Local Academic Syllabus Assistant

CampusMind AI is a local Retrieval-Augmented Generation (RAG) assistant for the **JNTU Kakinada B.Tech Artificial Intelligence & Data Science (R23)** curriculum (`144` PDF pages, `390` ChromaDB chunks), powered by `all-MiniLM-L6-v2`, hybrid keyword + semantic retrieval, `qwen3:1.7b` via Ollama, and a Streamlit UI.

---

## Prerequisites (Windows)

- **Python 3.11** (project virtual environment at `.\venv\`)
- **Ollama** installed locally ([https://ollama.com/download](https://ollama.com/download))
- Pre-built local artifacts included in the repository:
  - `data/raw/aids_curriculum.pdf`
  - `data/processed/pages.jsonl`, `data/processed/chunks.jsonl`, `data/processed/extraction_report.json`
  - `vectorstore/chroma_db/chroma.sqlite3`

---

## Setup & Launch (Windows PowerShell)

Run all commands from the project root (`CampusMind-AI`):

### 1. Activate the Virtual Environment & Install Dependencies

```powershell
.\venv\Scripts\Activate.ps1
pip install streamlit chromadb sentence-transformers requests pypdf
```

*(All required packages are already installed if using the existing `.\venv\` environment.)*

### 2. Start Ollama & Download `qwen3:1.7b`

In a separate PowerShell window (or if Ollama is not already running as a background service):

```powershell
ollama serve
```

Then pull the required local model:

```powershell
ollama pull qwen3:1.7b
```

Verify Ollama is reachable:

```powershell
Invoke-RestMethod http://localhost:11434/api/tags
```

### 3. Start the Streamlit Application

```powershell
.\venv\Scripts\streamlit.exe run app/app.py
```

Open the local URL printed by Streamlit (typically `http://localhost:8501`).

### 4. Ask a Question & Inspect Page Citations

1. Confirm the sidebar **System Status** shows both **Ollama** (`Ready`) and **ChromaDB** (`Ready`, `390` indexed chunks).
2. Click any suggested question (e.g., `"In which semester is Generative AI offered?"`) or type your own question in the chat input.
3. Inspect the generated answer, the `[PDF Page N]` citation pills below the response, and expand **View Retrieved Sources** to verify the exact retrieved PDF page text.

---

## Verification & Single-Inference RAM Measurement

### Run Non-LLM Regression & Infrastructure Tests

```powershell
.\venv\Scripts\python.exe -m evaluation.test_retrieval_regression
.\venv\Scripts\python.exe -m evaluation.test_answer_quality
```

### Measure Single-Inference Latency & Peak Python RAM

With Ollama running, run a single query (does not run the 25-question benchmark):

```powershell
.\venv\Scripts\python.exe scripts/measure_ram.py --question "In which semester is Generative AI offered?"
```

---

## Key Project Files

- `app/app.py`, `app/components/backend.py`, `app/components/styles.py` — Streamlit UI & backend wrapper
- `core/rag_pipeline.py` — Hybrid keyword + semantic RAG pipeline
- `evaluation/dataset/questions.json` — 25-question benchmark (`10 easy`, `10 hard`, `5 unanswerable`)
- `evaluation/FINAL_EVALUATION.xlsx` — Final reviewed evaluation sheet
- `evaluation/METRICS_SUMMARY.md` — Retrieval vs. answer-level metrics & 3 worst failures
- `FINAL_SUBMISSION_REPORT.md` — Complete project submission report
- `TOOLS_AND_WORK_LOG.md` — One-page tools, work log, and Week 1 roadmap
- `research/CampusMind_University_Research.xlsx` — Phase 2 audited 25-university research workbook

---

## Submission Checklist & Verification Commands

Before submitting, run the non-LLM regression suites and confirm all deliverables exist:

```powershell
.\venv\Scripts\python.exe -m evaluation.test_retrieval_regression
.\venv\Scripts\python.exe -m evaluation.test_answer_quality
.\venv\Scripts\python.exe -m py_compile app\app.py app\components\backend.py app\components\styles.py core\rag_pipeline.py scripts\measure_ram.py
```
