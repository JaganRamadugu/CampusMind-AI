# CampusMind AI — Tools & Work Log

## 1. Tools and Technologies Used

- **Programming Language:** Python 3.11
- **Development Environment:** Windows 11, PowerShell 5.1, Python virtual environment
- **PDF Extraction:** `pypdf`
- **Text Processing:** Custom Python chunking and preprocessing scripts
- **Embedding Model:** `sentence-transformers/all-MiniLM-L6-v2`
- **Vector Database:** ChromaDB
- **Local LLM Runtime:** Ollama
- **Language Model:** Qwen3 1.7B (fewer than 4 billion parameters)
- **RAG Architecture:** Hybrid keyword and semantic retrieval
- **Frontend:** Streamlit
- **Evaluation:** Custom Python evaluation scripts, retrieval metrics, answer-quality assessment and regression tests
- **Research and Reporting:** Microsoft Excel, Excel COM automation and Markdown documentation
- **Version Control:** Git and GitHub

## 2. Work Actually Completed

### 2.1 Local RAG Pipeline and Knowledge Base

1. Selected the JNTU Kakinada B.Tech Artificial Intelligence and Data Science R23 syllabus as the public knowledge source.
2. Extracted all 144 PDF pages, containing approximately 252,679 characters.
3. Processed the extracted text into 390 semantic chunks using a chunk size of 900 characters and 150-character overlap.
4. Generated embeddings locally using `all-MiniLM-L6-v2`.
5. Stored document embeddings and metadata in ChromaDB.
6. Integrated Ollama with the Qwen3 1.7B model for local answer generation.
7. Implemented hybrid keyword and semantic retrieval in `core/rag_pipeline.py`.
8. Improved retrieval and table interpretation through structural matching, lexical weighting, table-row formatting and improved handling of academic terminology.
9. Implemented page-level source references so answers can be traced to the original syllabus.

### 2.2 Streamlit Frontend

Developed a Streamlit interface with:

- Light and dark themes.
- Ollama and ChromaDB connection status.
- Suggested questions.
- AI-generated answers.
- PDF page citation indicators.
- Expandable source-document sections.

Tested the frontend locally and verified its integration with the RAG backend.

### 2.3 Evaluation and Regression Testing

Created and maintained a benchmark containing exactly 25 questions:

- 10 easy questions.
- 10 hard questions.
- 5 unanswerable questions.

Completed evaluation of all 25 questions using the local pipeline.

Implemented retrieval and answer-quality evaluation, including:

- Hit Rate@5.
- Precision@5.
- Mean Reciprocal Rank (MRR).
- Answer correctness.
- Citation accuracy.
- Hallucination frequency.
- Response latency.

Executed regression tests:

- Retrieval regression tests: **8/8 passed**.
- Answer-quality tests: **5/5 passed**.

Preserved historical evaluation results and created updated evaluation reports and an Excel workbook.

The reviewed answerable-question metrics were:

- Weighted answer accuracy: **85%**.
- Strict full-credit accuracy: **75%**.
- Inline citation accuracy: **25%**.
- Hallucination frequency: **20%**.

These answer-quality metrics are based on the 20 reviewed answerable questions. Unanswerable-question refusal results are documented separately.

The full 50-generation LLM benchmark was not rerun after the final retrieval changes. Historical benchmark results were preserved rather than presented as new post-fix generation results.

### 2.4 Performance and Memory Measurement

Performed a local single-inference performance measurement using the question:

"In which semester is Generative AI offered?"

Results:

- Retrieved PDF page: **116**.
- Retrieval time: **0.0610 seconds**.
- Generation time: **4.4802 seconds**.
- Total response time: **4.5412 seconds**.
- Peak Python RSS: **612.85 MB**.

The Python memory measurement excludes the separate Ollama server process.

The generated answer correctly identified **IV Year I Semester**.

### 2.5 University Research

Created a research workbook covering 25 private universities in India.

The workbook contains six sheets:

1. University Master.
2. Evaluation and Scoring.
3. Placement Data.
4. Fees Data.
5. Sources.
6. Methodology.

Developed a weighted scoring framework to compare universities based on their suitability for AI-enabled campuses.

Performed additional fee, placement and source URL audits and checked spreadsheet formulas.

The results are comparative research estimates, not official university rankings.

## 3. Time Spent

- **Total Time Spent:** 6 hours.
- **Time Tracking Method:** User-reported total time spent on the assignment.

## 4. What I Would Build in Week One If Selected

### 1. Deterministic Table and Elective Row Parser

Replace raw text-based table interpretation with a structured JSON or Markdown table extraction pipeline.

Focus on course-structure pages and complex elective tables to reduce row misalignment, incorrect semester attribution and category confusion.

### 2. Post-Generation Citation and Page-Bound Verifier

Implement a verification layer that checks generated page references against retrieved source metadata.

The verifier would:

- Detect invalid page numbers.
- Remove unsupported citations.
- Add verified source references when appropriate.
- Ensure generated answers remain grounded in retrieved document content.

### 3. Production-Ready Evaluation and Monitoring

Expand the evaluation framework to monitor:

- Answer correctness.
- Citation reliability.
- Unanswerable-question refusal behavior.
- Hallucination frequency.
- Retrieval quality.
- Response latency.
- Python and Ollama memory consumption.

Introduce automated regression evaluation whenever retrieval, prompts or model configurations change.

### 4. Multi-Document Campus Knowledge Assistant

Extend CampusMind AI beyond a single syllabus to support multiple university documents, such as:

- Academic regulations.
- Examination guidelines.
- Course syllabi.
- University policies.
- Student handbooks.

The goal would be to develop a privacy-focused, locally deployable campus knowledge assistant.