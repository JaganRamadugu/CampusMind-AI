# CampusMind AI — System Architecture

CampusMind AI is a fully local Retrieval-Augmented Generation (RAG) system built for querying the **JNTU Kakinada B.Tech AI & Data Science (R23)** curriculum PDF (`144` pages). All document processing, vector indexing, embedding, retrieval, and LLM inference run locally without external cloud APIs.

---

## 1. Document Ingestion Pipeline

Offline preprocessing scripts transform the raw university PDF into both a page-level JSONL store (for exact lexical/structural matching) and a chunked ChromaDB vector index (for semantic similarity search):

```mermaid
flowchart TD
    A["Public University PDF<br/>(data/raw/aids_curriculum.pdf, 144 pages)"] --> B["PDF Text Extraction<br/>(scripts/extract_pdf.py via PyMuPDF)"]
    B --> C["Cleaned Page Store & Report<br/>(data/processed/pages.jsonl, extraction_report.json)"]
    C --> D["Overlapping Text Chunking<br/>(scripts/chunk_text.py: size=900, overlap=150)"]
    D --> E["390 Text Chunks<br/>(data/processed/chunks.jsonl)"]
    E --> F["Local Embeddings<br/>(scripts/embed_store.py: all-MiniLM-L6-v2 on CPU)"]
    F --> G["ChromaDB Vector Index<br/>(vectorstore/chroma_db/, collection: campusmind_documents)"]
```

---

## 2. Runtime Query & Hybrid RAG Pipeline

At query time, `app/app.py` delegates to `app/components/backend.py`, which calls `core/rag_pipeline.py` (`ask_question` → `retrieve_context` + `generate_answer`):

```mermaid
flowchart TD
    U["User"] --> ST["Streamlit Frontend<br/>(app/app.py + components/backend.py)"]
    ST --> RAG["RAG Pipeline<br/>(core/rag_pipeline.py: ask_question)"]
    RAG --> RET["Hybrid Retrieval<br/>(retrieve_context, TOP_K=5)"]

    RET --> KW["In-Memory Lexical & Structural Search<br/>(pages.jsonl IDF index + Year/Sem/Elective regex)"]
    RET --> EMB["Local Embedding Model<br/>(all-MiniLM-L6-v2 on CPU)"]
    EMB --> CHROMA["ChromaDB Retrieval<br/>(vectorstore/chroma_db/ semantic_search)"]

    KW --> MERGE["Deduplication, Ranking & Context Formatting<br/>(Banner Hoisting + Table Row Alignment + Ascending Page Order)"]
    CHROMA --> MERGE

    MERGE --> PROMPT["Prompt Construction<br/>(Page-Isolation, L-T-P-C & Citation Guardrails)"]
    PROMPT --> OLLAMA["Ollama Local LLM<br/>(http://localhost:11434/api/chat — qwen3:1.7b, temp=0.1)"]
    OLLAMA --> ANS["Generated Answer"]
    MERGE --> CITE["Source Page Citations<br/>(selected_sources metadata)"]

    ANS --> RESP["Streamlit Response<br/>(Answer + Citation Pills + Expandable Source Cards)"]
    CITE --> RESP
```

---

## 3. Component Responsibilities

| Component | Path | Responsibility |
| :--- | :--- | :--- |
| **Streamlit UI** | `app/app.py`, `app/components/styles.py` | Chat interface, Light/Dark theme, suggested prompts, `[PDF Page N]` citation pills, and source cards |
| **Backend Adapter** | `app/components/backend.py` | Cached initialization of `core.rag_pipeline`, Ollama health check, and document metadata loading |
| **Hybrid RAG Engine** | `core/rag_pipeline.py` | IDF-weighted keyword search, ChromaDB semantic search, banner hoisting, table row alignment, and Ollama `qwen3:1.7b` generation |
| **Ingestion Scripts** | `scripts/extract_pdf.py`, `scripts/chunk_text.py`, `scripts/embed_store.py` | Reproducible PDF extraction, chunking, and ChromaDB indexing |
| **Evaluation Suite** | `evaluation/evaluate.py`, `evaluation/metrics.py`, `evaluation/compare.py` | Page-level retrieval metrics (`Hit Rate@5`, `Precision@5`, `MRR`) and regression/infrastructure tests |
