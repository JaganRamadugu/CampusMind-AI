"""Reproducible evaluation runner comparing Semantic RAG vs Hybrid RAG.

Usage (from project root):
    python -m evaluation.evaluate
    python -m evaluation.evaluate --limit 3
    python -m evaluation.evaluate --generate-answers
    python -m evaluation.evaluate --limit 3 --generate-answers

This script reuses the existing functions in ``core/rag_pipeline.py`` without
modifying the pipeline, ChromaDB store, or extracted data.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from evaluation.compare import generate_comparison_report, print_comparison_summary
from evaluation.metrics import (
    aggregate_metrics,
    compute_question_metrics,
    dedupe_preserve_order,
)
from evaluation.review_answers import generate_answer_review_csv

DEFAULT_DATASET_PATH = PROJECT_ROOT / "evaluation" / "dataset" / "questions.json"
DEFAULT_RESULTS_DIR = PROJECT_ROOT / "evaluation" / "results"
EMPTY_CONTEXT_FALLBACK = (
    "The provided syllabus context does not contain enough information "
    "to answer this question."
)


def load_dataset(dataset_path: Path) -> list[dict[str, Any]]:
    """Load and lightly validate benchmark questions from JSON."""
    with open(dataset_path, "r", encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list) or not data:
        raise ValueError(f"Dataset at {dataset_path} must be a non-empty JSON list.")
    return data


def format_context_from_chunks(chunks: list[dict[str, Any]]) -> str:
    """Format retrieved chunks using the exact ``[PDF Page N]`` convention."""
    parts = [
        f"[PDF Page {item['page_number']}]\n{item['text']}"
        for item in chunks
    ]
    return "\n\n".join(parts)


def format_citations(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Create compact citation summaries preserving page, chunk, and source type."""
    citations: list[dict[str, Any]] = []
    for item in items:
        entry: dict[str, Any] = {
            "page_number": int(item["page_number"]),
            "chunk_id": item.get("chunk_id", ""),
            "source_type": item.get("source_type", "semantic"),
        }
        if isinstance(item.get("distance"), (int, float)):
            entry["distance"] = round(float(item["distance"]), 6)
        citations.append(entry)
    return citations


def _maybe_generate_answer(
    generate_fn: Any,
    question: str,
    context: str,
    should_generate: bool,
) -> tuple[str | None, float | None, str | None]:
    """Optionally run LLM answer generation and measure latency."""
    if not should_generate:
        return None, None, None

    if not context.strip():
        return EMPTY_CONTEXT_FALLBACK, 0.0, None

    started = time.perf_counter()
    try:
        answer = generate_fn(question, context)
        elapsed = time.perf_counter() - started
        return str(answer), round(elapsed, 4), None
    except Exception as exc:
        elapsed = time.perf_counter() - started
        return None, round(elapsed, 4), f"{type(exc).__name__}: {exc}"


def evaluate_baseline_item(
    item: dict[str, Any],
    semantic_search_fn: Any,
    generate_fn: Any,
    top_k: int,
    generate_answers: bool,
) -> dict[str, Any]:
    """Evaluate the semantic-only baseline on one benchmark question."""
    question = item["question"]
    relevant_pages = [int(p) for p in item["relevant_pages"]]

    ret_start = time.perf_counter()
    raw_chunks = semantic_search_fn(question)
    ret_latency = round(time.perf_counter() - ret_start, 4)

    annotated_chunks: list[dict[str, Any]] = []
    for chunk in raw_chunks:
        annotated = dict(chunk)
        annotated["source_type"] = "semantic"
        if isinstance(annotated.get("distance"), (int, float)):
            annotated["distance"] = round(float(annotated["distance"]), 6)
        annotated_chunks.append(annotated)

    raw_pages = [int(c["page_number"]) for c in annotated_chunks]
    unique_pages = dedupe_preserve_order(raw_pages)
    context = format_context_from_chunks(annotated_chunks)

    answer, gen_latency, gen_error = _maybe_generate_answer(
        generate_fn,
        question,
        context,
        should_generate=generate_answers,
    )
    total_latency = round(ret_latency + (gen_latency or 0.0), 4)

    metrics = compute_question_metrics(unique_pages, relevant_pages, k=top_k)

    return {
        "id": item["id"],
        "category": item["category"],
        "question": question,
        "expected_answer": item["expected_answer"],
        "expected_facts": item["expected_facts"],
        "relevant_pages": relevant_pages,
        "method": "baseline_semantic",
        "retrieved_pages_raw": raw_pages,
        "retrieved_pages": unique_pages,
        "unique_page_count": len(unique_pages),
        "source_type_counts": {"semantic": len(annotated_chunks)},
        "citations": format_citations(annotated_chunks),
        "retrieved_chunks": annotated_chunks,
        "retrieval_latency_s": ret_latency,
        "generation_latency_s": gen_latency,
        "total_latency_s": total_latency,
        "answer": answer,
        "generation_error": gen_error,
        "metrics": metrics,
    }


def evaluate_hybrid_item(
    item: dict[str, Any],
    retrieve_context_fn: Any,
    generate_fn: Any,
    top_k: int,
    generate_answers: bool,
) -> dict[str, Any]:
    """Evaluate the existing hybrid retrieval pipeline on one benchmark question."""
    question = item["question"]
    relevant_pages = [int(p) for p in item["relevant_pages"]]

    ret_start = time.perf_counter()
    context, sources = retrieve_context_fn(question)
    ret_latency = round(time.perf_counter() - ret_start, 4)

    annotated_sources: list[dict[str, Any]] = []
    for src in sources:
        entry = dict(src)
        if isinstance(entry.get("distance"), (int, float)):
            entry["distance"] = round(float(entry["distance"]), 6)
        annotated_sources.append(entry)

    raw_pages = [int(s["page_number"]) for s in annotated_sources]
    unique_pages = dedupe_preserve_order(raw_pages)
    type_counts = dict(Counter(s.get("source_type", "unknown") for s in annotated_sources))

    answer, gen_latency, gen_error = _maybe_generate_answer(
        generate_fn,
        question,
        context,
        should_generate=generate_answers,
    )
    total_latency = round(ret_latency + (gen_latency or 0.0), 4)

    metrics = compute_question_metrics(unique_pages, relevant_pages, k=top_k)

    return {
        "id": item["id"],
        "category": item["category"],
        "question": question,
        "expected_answer": item["expected_answer"],
        "expected_facts": item["expected_facts"],
        "relevant_pages": relevant_pages,
        "method": "hybrid_rag",
        "retrieved_pages_raw": raw_pages,
        "retrieved_pages": unique_pages,
        "unique_page_count": len(unique_pages),
        "source_type_counts": type_counts,
        "citations": format_citations(annotated_sources),
        "retrieved_sources": annotated_sources,
        "retrieval_latency_s": ret_latency,
        "generation_latency_s": gen_latency,
        "total_latency_s": total_latency,
        "answer": answer,
        "generation_error": gen_error,
        "metrics": metrics,
    }


def _save_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        json.dump(payload, file, indent=2, ensure_ascii=False)


def run_evaluation(
    dataset_path: Path = DEFAULT_DATASET_PATH,
    results_dir: Path = DEFAULT_RESULTS_DIR,
    generate_answers: bool = False,
    limit: int | None = None,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    """Run baseline Semantic RAG and Hybrid RAG evaluations and persist outputs."""
    dataset = load_dataset(dataset_path)
    if limit is not None:
        if limit <= 0:
            raise ValueError("--limit must be a positive integer.")
        dataset = dataset[:limit]

    # Import existing RAG pipeline without altering it.
    from core import rag_pipeline

    top_k = int(getattr(rag_pipeline, "TOP_K", 5))
    llm_model = getattr(rag_pipeline, "LLM_MODEL", "qwen3:1.7b")
    embedding_model = getattr(rag_pipeline, "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    collection_name = getattr(rag_pipeline, "COLLECTION_NAME", "campusmind_documents")
    chunk_count = int(rag_pipeline.collection.count())
    page_count = len(getattr(rag_pipeline, "PAGES", []))

    mode = "full_with_generation" if generate_answers else "retrieval_only"
    timestamp = datetime.now(timezone.utc).isoformat()

    print(f"\nStarting CampusMind AI RAG evaluation ({mode}) on {len(dataset)} question(s)...")

    baseline_records: list[dict[str, Any]] = []
    hybrid_records: list[dict[str, Any]] = []

    for idx, item in enumerate(dataset, start=1):
        print(f"[{idx}/{len(dataset)}] {item['id']}: {item['question']}")

        # Baseline: semantic search ONLY (never calls keyword_search)
        base_rec = evaluate_baseline_item(
            item=item,
            semantic_search_fn=rag_pipeline.semantic_search,
            generate_fn=rag_pipeline.generate_answer,
            top_k=top_k,
            generate_answers=generate_answers,
        )
        baseline_records.append(base_rec)

        # Hybrid: existing retrieve_context() from core.rag_pipeline
        hyb_rec = evaluate_hybrid_item(
            item=item,
            retrieve_context_fn=rag_pipeline.retrieve_context,
            generate_fn=rag_pipeline.generate_answer,
            top_k=top_k,
            generate_answers=generate_answers,
        )
        hybrid_records.append(hyb_rec)

        print(
            f"   Baseline pages={base_rec['retrieved_pages']} "
            f"HR@5={base_rec['metrics'][f'hit_rate_at_{top_k}']} "
            f"P@5={base_rec['metrics'][f'precision_at_{top_k}']} "
            f"RR={base_rec['metrics']['reciprocal_rank']:.3f}"
        )
        print(
            f"   Hybrid   pages={hyb_rec['retrieved_pages']} "
            f"types={hyb_rec['source_type_counts']} "
            f"HR@5={hyb_rec['metrics'][f'hit_rate_at_{top_k}']} "
            f"P@5={hyb_rec['metrics'][f'precision_at_{top_k}']} "
            f"RR={hyb_rec['metrics']['reciprocal_rank']:.3f}"
        )

    common_meta = {
        "timestamp_utc": timestamp,
        "mode": mode,
        "generate_answers": generate_answers,
        "dataset_path": str(dataset_path),
        "total_questions": len(dataset),
        "limit": limit,
        "top_k": top_k,
        "llm_model": llm_model,
        "embedding_model": embedding_model,
        "collection_name": collection_name,
        "indexed_chunks": chunk_count,
        "extracted_pages": page_count,
    }

    baseline_payload = {
        "metadata": {**common_meta, "method": "baseline_semantic"},
        "summary": aggregate_metrics(baseline_records, k=top_k),
        "results": baseline_records,
    }
    hybrid_payload = {
        "metadata": {**common_meta, "method": "hybrid_rag"},
        "summary": aggregate_metrics(hybrid_records, k=top_k),
        "results": hybrid_records,
    }

    baseline_path = results_dir / "baseline_results.json"
    hybrid_path = results_dir / "hybrid_results.json"
    comparison_path = results_dir / "comparison_report.json"
    review_csv_path = results_dir / "answer_review.csv"

    _save_json(baseline_path, baseline_payload)
    _save_json(hybrid_path, hybrid_payload)

    comparison = generate_comparison_report(
        baseline_path=baseline_path,
        hybrid_path=hybrid_path,
        output_path=comparison_path,
    )
    generate_answer_review_csv(
        baseline_path=baseline_path,
        hybrid_path=hybrid_path,
        output_path=review_csv_path,
    )

    print_comparison_summary(comparison)
    print(f"\nSaved baseline results:  {baseline_path}")
    print(f"Saved hybrid results:    {hybrid_path}")
    print(f"Saved comparison report: {comparison_path}")
    print(f"Saved answer review CSV: {review_csv_path}")

    return baseline_payload, hybrid_payload, comparison


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Evaluate CampusMind AI Semantic RAG baseline vs Hybrid RAG."
    )
    parser.add_argument(
        "--generate-answers",
        action="store_true",
        help="Generate LLM answers via Ollama (Qwen3) for both retrieval methods.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Evaluate only the first N benchmark questions (useful for quick smoke tests).",
    )
    parser.add_argument(
        "--dataset",
        type=Path,
        default=DEFAULT_DATASET_PATH,
        help="Path to the benchmark questions JSON file.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_RESULTS_DIR,
        help="Directory where JSON/CSV outputs will be written.",
    )
    return parser


def main() -> None:
    parser = build_arg_parser()
    args = parser.parse_args()
    run_evaluation(
        dataset_path=args.dataset,
        results_dir=args.output_dir,
        generate_answers=args.generate_answers,
        limit=args.limit,
    )


if __name__ == "__main__":
    main()
