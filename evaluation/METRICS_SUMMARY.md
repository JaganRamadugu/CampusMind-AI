# CampusMind AI — Evaluation Metrics Summary & Failure Analysis

**Sources:** [evaluation/FINAL_EVALUATION.xlsx](file:///c:/Users/rjaga/OneDrive/Documents/PROJECTS/CampusMind-AI/evaluation/FINAL_EVALUATION.xlsx), [evaluation/results/comparison_report.json](file:///c:/Users/rjaga/OneDrive/Documents/PROJECTS/CampusMind-AI/evaluation/results/comparison_report.json), [evaluation/results_v3/comparison_report.json](file:///c:/Users/rjaga/OneDrive/Documents/PROJECTS/CampusMind-AI/evaluation/results_v3/comparison_report.json)  
**Final Benchmark Dataset (`evaluation/dataset/questions.json`):** Exactly **25 questions** — **`10` easy**, **`10` hard**, **`5` unanswerable** (`Q26`–`Q30`).

---

## 1. Retrieval Improvement Summary (Before vs. After)

The retrieval upgrade (`results/` → `results_v2/` & `results_v3/`) replaced baseline semantic-only chunk search with **hybrid keyword + semantic retrieval** (`core/rag_pipeline.py`), adding:
- Full-page keyword matching for exact headings/semesters/elective labels alongside ChromaDB semantic search (`TOP_K = 5`).
- Bottom-anchored course banner hoisting onto `[PDF Page N | ...]` headers and course-structure `[Row N]` table alignment.
- Ascending PDF page context ordering and cross-subject distractor suppression (`Q12`, `Q14`, `Q24`).

---

## 2. Retrieval Metrics vs. Answer-Level Metrics

Retrieval metrics measure whether the **correct PDF pages** were fetched in the top 5 results. Answer-level metrics measure whether the **LLM's generated text** actually answered the question accurately, cited pages inline, and avoided hallucinations.

### 2.1 Retrieval Performance (`20` Answerable Questions in Final Benchmark vs. `25`-Question Preserved Runs)

| Scope | Benchmark Run | Hit Rate@5 (Base → Hybrid) | Precision@5 (Base → Hybrid) | MRR (Base → Hybrid) | Avg Retrieval Latency |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Final 20 Answerable** (`10 easy`, `10 hard`) | `results/` → `results_v3/` | `0.850 → 1.000` (`+0.150`) | `0.210 → 0.280` (`+0.070`) | `0.6125 → 1.0000` (`+0.3875`) | `0.0589s → 0.0360s` |
| **Historical 25-Question Saved Run** | `results/` (original hybrid) | `0.880 → 1.000` (`+0.120`) | `0.208 → 0.216` (`+0.008`) | `0.6500 → 0.9233` (`+0.2733`) | `0.0543s → 0.0596s` |
| **Historical 25-Question Saved Run** | `results_v3/` (improved hybrid) | `0.880 → 1.000` (`+0.120`) | `0.208 → 0.264` (`+0.056`) | `0.6500 → 1.0000` (`+0.3500`) | `0.0362s → 0.0372s` |

### 2.2 Reviewed Answer-Level & Refusal Metrics (`25` Evaluated Questions in `FINAL_EVALUATION.xlsx`)

| Metric | Observed Value | Calculation / Basis |
| :--- | :---: | :--- |
| **Answerable Accuracy (Weighted, `20Q`)** | **`85.0%`** (`17.0 / 20`) | `15` full (`1.0`), `4` partial (`0.5`), `1` wrong (`0.0`) across `Q01`–`Q25` answerable subset |
| **Strict Full-Credit Accuracy (`20Q`)** | **`75.0%`** (`15 / 20`) | Answerable questions scoring `1.0` with all expected facts present |
| **Unanswerable Refusal Rate (`5Q`)** | **`100.0%`** (`5 / 5`) | Live `qwen3:1.7b` tests on `Q26`–`Q30`: `5/5` properly refused using PDF evidence (`0` hallucinations) |
| **Inline Answer Citation Accuracy (`20Q`)** | **`25.0%`** (`5 / 20`) | `5` answerable responses included valid inline `PDF Page N` citations (`Q01, Q02, Q05, Q22, Q24`); `14` omitted inline page numbers; `1` (`Q25`) cited wrong/footer page `170`. *(Note: Pipeline `retrieved_pages` metadata was `100%` accurate; `Q26`–`Q30` are `N/A (Refusal)`.)* |
| **Hallucination Frequency (`25Q` Evaluated)** | **`16.0%`** (`4 / 25`) | `4` hallucinations (`Q05, Q17, Q20, Q25`) across `25` evaluated questions (`20` answerable + `5` unanswerable). On the `20` answerable questions alone: `4 / 20 = 20.0%`. |
| **Average Retrieval Time (`20Q` / `5Q`)** | **`0.0360 s`** / **`0.0359 s`** | Improved Hybrid: `0.0360 s` (`20Q` in `results_v3/`); `0.0359 s` (`5Q` live `Q26`–`Q30`); Baseline (`20Q`): `0.0589 s` |
| **Average Response Time (`20Q` / `5Q`)** | **`21.1183 s`** / **`12.5251 s`** | Improved Hybrid: `21.1183 s` (`20Q` in `results_v3/`); `12.5251 s` (`5Q` live `Q26`–`Q30`: `9.15s, 12.44s, 13.15s, 20.52s, 7.37s`) |
| **Peak RAM Usage (Single Inference)** | **`612.85 MB`** | Measured via `scripts/measure_ram.py` on one live inference (retrieved page `116`, retrieval `0.0610 s`, generation `4.4802 s`, total `4.5412 s`); Python RSS excludes the separate Ollama server process |

---

## 3. Explicit Disclosures & Limitations

1. **Peak RAM Usage:** Not recorded during the saved 25-question benchmark runs; measured separately via `scripts/measure_ram.py` on a single live inference (`612.85 MB` peak Python RSS, retrieved page `116`, `0.0610 s` retrieval, `4.4802 s` generation, `4.5412 s` total). Python RSS excludes the separate Ollama server process.
2. **Manual Grading Limitations:** Grading in `evaluation/FINAL_EVALUATION.xlsx` reflects a structured review of saved `results_v3/hybrid_results.json` text (`20` answerable) and live `Q26`–`Q30` refusal outputs (`5` unanswerable); `evaluation/results/answer_review.csv` (`n=0`) remains unpopulated.
3. **Targeted Live Tests vs. Full Benchmark:** Live post-fix `qwen3:1.7b` checks were verified on `Q02, Q15, Q17, Q18, Q25` (answerable) and `Q26`–`Q30` (unanswerable), reusing saved `results_v3` outputs for the remaining answerable questions rather than rerunning a full 50-generation benchmark.

---

## 4. Three Worst Observed Failures

### Failure 1 — Wrong Elective Row Selection (`Q20`, Score: `0.0`, Hallucination: `Yes`)
- **What Happened:** On `"Which subjects are included in Professional Elective-IV?"`, the improved hybrid retriever fetched `PDF Page 116`, yet `qwen3:1.7b` output **Professional Elective-V** subjects (`Explainable AI`, `Expert Systems`, `Reinforcement Learning`, `High Performance Computing`) instead of **Professional Elective-IV** (`Agentic AI`, `Blockchain Technology`, `DevOps`, `Robotic Process Automation`, `12-Week SWAYAM/NPTEL`).
- **Root Cause:** On `PDF Page 116`, Professional Elective-IV and Professional Elective-V sit in adjacent rows of the same table; the `1.7B` model confused neighboring `[Row N]` blocks.
- **Fixes Already Implemented:** `core/rag_pipeline.py` reconstructs table rows with explicit `[Row N]` prefixes and includes a row-alignment guardrail in the system prompt (`test_answer_quality.py`).
- **Remaining Limitation:** `qwen3:1.7b` still occasionally swaps adjacent table rows when multiple elective groups appear on one page.

### Failure 2 — Printed Footer Page Hallucination (`Q25`, Citation: `0.0`, Hallucination: `Yes`)
- **What Happened:** On `"What are the course objectives of Prompt Engineering and what is its category and credit structure?"`, `qwen3:1.7b` extracted all 5 objectives, category (`Skill Enhancement Course`), and credits (`L=0, T=1, P=2, Credits=2`) accurately, but cited **`PDF Page 170`** instead of **`PDF Page 139`** (the PDF has `144` pages).
- **Root Cause:** Extracted syllabus pages contain printed document footer numbers that differ from 1-indexed PDF page numbers; the `1.7B` model copied a printed/spurious number instead of the hoisted `[PDF Page 139 | ...]` header.
- **Fixes Already Implemented:** Bottom-anchored course banners are hoisted onto `[PDF Page N | ...]` headers (`test_answer_quality.py` verifies `PDF Page 139`).
- **Remaining Limitation:** Small local models (`1.7B`) do not consistently follow inline `[PDF Page N]` citation formatting (`25.0%` inline compliance) and can confuse printed page numbers with PDF page numbers.

### Failure 3 — Baseline Semantic-Only Miss (`Q01` & `Q05` Baseline, Plus `Q05` Category Leakage)
- **What Happened:** In `evaluation/results/baseline_results.json`, semantic-only search completely missed `PDF Page 1` and `PDF Page 2` on `Q01` (retrieving `[144, 117, 136, 143, 49]`), causing `qwen3:1.7b` to answer with IV Year credits (`24`) instead of II Year (`20` and `21`). On `Q05`, baseline missed `PDF Page 1`, and even when Hybrid `v3` retrieved `[1]`, `qwen3:1.7b` included `BS&H` and `Engineering Science` rows under `Professional Core` and omitted the two lab courses.
- **Root Cause:** Pure semantic embeddings (`all-MiniLM-L6-v2`) struggle with exact semester/heading anchors, while `1.7B` generation struggles with strict category filtering inside dense multi-row structure tables.
- **Fixes Already Implemented:** Hybrid keyword + semantic retrieval raised `Hit Rate@5` to `1.00` and `MRR` to `1.00` (`0` regressions), and distractor suppression eliminated cross-subject page leaks (`Q12`, `Q14`, `Q24`).
- **Remaining Limitation:** Retrieval is solved (`1.00` MRR); remaining errors are **LLM extraction/formatting errors** from `qwen3:1.7b` (category filtering in `Q05`, minor omissions in `Q21`/`Q24`, and cross-lab conflation in `Q17`).
