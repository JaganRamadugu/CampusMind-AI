# CampusMind AI — RAG Evaluation Framework

This evaluation suite provides a reproducible, page-level comparison between:

1. **Baseline (Semantic-Only RAG)**: Uses the existing `core.rag_pipeline.semantic_search()` function against ChromaDB (`campusmind_documents`, 390 chunks, `all-MiniLM-L6-v2`, `TOP_K=5`). It never calls `keyword_search()`.
2. **Hybrid RAG**: Uses the existing `core.rag_pipeline.retrieve_context()` function combining keyword full-page matching and semantic chunk retrieval.

When `--generate-answers` is passed, **both** systems generate answers using the exact same `core.rag_pipeline.generate_answer()` function, prompt, Qwen3 1.7B model, temperature (`0.1`), and `[PDF Page N]` citation format.

The existing `core/rag_pipeline.py`, Streamlit frontend, ChromaDB vector store, and extracted JSONL files are never modified.

---

## Directory Structure

```text
evaluation/
├── dataset/
│   └── questions.json          # 25 verified benchmark questions
├── results/
│   ├── .gitkeep
│   ├── baseline_results.json   # Semantic-only retrieval (+ optional answers)
│   ├── hybrid_results.json     # Hybrid retrieval (+ optional answers)
│   ├── comparison_report.json  # Aggregate & per-question comparison
│   └── answer_review.csv       # Side-by-side manual grading sheet
├── evaluate.py                 # Main evaluation runner (CLI)
├── metrics.py                  # Hit Rate@5, Precision@5, MRR, aggregation
├── compare.py                  # Standalone comparison report generator
├── review_answers.py           # CSV exporter & manual score summarizer
└── README.md
```

---

## How the Benchmark Dataset Was Created

Every item in `evaluation/dataset/questions.json` was manually verified against the actual extracted text in `data/processed/pages.jsonl` (144 pages, JNTU Kakinada B.Tech AI & Data Science R23 syllabus).

The **25 questions** span:
- Course structure and semester totals (II Year, III Year, IV Year, MOOC rule)
- Professional Core subjects (e.g., ADS&AA, Java, DBMS normalization)
- Artificial Intelligence (search algorithms, prerequisites, expert systems)
- Introduction to Data Science (Neo4j/Cypher/nltk/SQLite, Hadoop/CAP/BASE/NoSQL)
- Statistical Methods for Data Science (distributions, hypothesis testing)
- Principles of Machine Learning (objectives, linear discriminants, MLPs)
- Laboratory subjects and experiments (AI Lab, DS Python Lab, DL & NLP Lab, DWDM Lab, Data Visualization Lab)
- Third-year subjects & electives (PE-I, PE-II, Deep Learning)
- Professional Elective-IV (existing tested question)
- Professional Elective-V (existing tested question)
- Generative AI (existing tested question + objectives/frameworks)
- Explainable AI (elective placement + Unit III interpretability methods)
- Course objectives and skill enhancement structure (Prompt Engineering)

Each entry contains: `id`, `category`, `question`, `expected_answer`, `expected_facts`, and `relevant_pages` (actual `page_number` integers from `pages.jsonl`).

---

## Commands (PowerShell, from project root)

Activate the project environment first (or replace `python` with `.\venv\Scripts\python.exe`):

```powershell
.\venv\Scripts\Activate.ps1
```

### 1. Retrieval-only evaluation (fast, no LLM calls)

```powershell
python -m evaluation.evaluate
```

### 2. Quick 3-question smoke test

```powershell
python -m evaluation.evaluate --limit 3
```

### 3. Full evaluation with Qwen3 1.7B answer generation (50 LLM calls)

Requires Ollama running locally with `qwen3:1.7b` installed:

```powershell
python -m evaluation.evaluate --generate-answers
```

### 4. Recompute comparison report from saved results

```powershell
python -m evaluation.compare
```

### 5. Summarize completed manual answer reviews

```powershell
python -m evaluation.review_answers --summarize
```

*(Running `python -m evaluation.review_answers` without `--summarize` regenerates `answer_review.csv` from the saved result JSONs.)*

---

## Retrieval Metrics (`metrics.py`)

All retrieval metrics are calculated at the **PDF page level** using `relevant_pages` as ground truth:

- **Deduplication**: Duplicate page numbers from multiple chunks on the same page are removed while preserving first-seen ranking order so a page is never counted twice.
- **Hit Rate@5**: `1.0` if **any** ground-truth relevant page appears in the first 5 unique retrieved pages; otherwise `0.0`.
- **Precision@5**: `(number of unique relevant pages in first 5 unique retrieved pages) / 5`. Missing positions (fewer than 5 unique retrieved pages) count as non-relevant because the denominator is always `5`.
- **Mean Reciprocal Rank (MRR)**: Mean of `1 / rank` where `rank` (1-indexed) is the position of the **first** relevant unique page among the top 5 unique pages (`0.0` if none is found).

> **Note on Hybrid Precision@5**: When `keyword_search()` returns a strong exact match (`score >= 0.70`), `core/rag_pipeline.py` intentionally returns at most 2 full PDF pages instead of 5 chunks. Because Precision@5 always divides by 5, a concise 1–2 page exact retrieval can show **higher Hit Rate@5 / MRR** while having a **lower Precision@5** ceiling (max `0.40` for 2 pages). Always inspect all three metrics alongside `unique_page_count`.

---

## Manual Answer & Citation Evaluation

This framework intentionally does **not** automatically mark generated answers as correct.

After running `python -m evaluation.evaluate --generate-answers`, open `evaluation/results/answer_review.csv` in Excel, Google Sheets, or LibreOffice Calc and grade each row against `expected_answer`, `expected_facts`, and `relevant_pages`:

| Column | Suggested Scale | Criteria |
| --- | --- | --- |
| `manual_baseline_correctness_score` / `manual_hybrid_correctness_score` | `0`, `0.5`, `1` | `1` = all key expected facts accurately stated with no hallucinations; `0.5` = partially correct or missing facts; `0` = wrong, unsupported, or refuses despite context |
| `manual_baseline_citation_accuracy_score` / `manual_hybrid_citation_accuracy_score` | `0`, `0.5`, `1` | `1` = cited PDF pages actually support every claim; `0.5` = some relevant pages cited with missing/irrelevant citations; `0` = wrong or missing citations |
| `reviewer_notes` | Free text | Notes on year/semester confusion, hallucinations, missing items, or formatting |

Once filled in and saved, run:

```powershell
python -m evaluation.review_answers --summarize
```

---

## Interpreting `comparison_report.json`

- **`metrics`**: Shows `baseline`, `hybrid`, and `delta` (`hybrid - baseline`) for `hit_rate_at_5`, `precision_at_5`, and `mrr`. Positive delta favors Hybrid RAG.
- **`latency_seconds`**: Shows mean retrieval, generation (when available), and total latencies in seconds for both systems.
- **`mrr_win_loss_tie`**: Counts how many questions improved, regressed, or tied on Reciprocal Rank under Hybrid RAG.
- **`by_category`**: Breaks down retrieval metrics and deltas by syllabus category to reveal where keyword matching helps most (e.g., exact headings like PE-IV/PE-V/Generative AI) vs semantic search.
- **`per_question`**: Full side-by-side page lists, hybrid `source_type_counts`, and metric deltas for every evaluated question.
