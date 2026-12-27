"""Retrieval evaluation metrics for CampusMind AI.

All metrics operate at the PDF page level:
- Duplicate page numbers in the ranked retrieval list are removed while
  preserving first-seen ranking order so duplicates never double-count.
- Missing slots among the top ``k`` positions count as non-relevant for
  Precision@k.
- Hit Rate@k is 1.0 if at least one relevant page appears in the first ``k``
  unique retrieved pages, else 0.0.
- Reciprocal Rank is ``1 / rank`` of the first relevant unique page within
  the top ``k`` positions, else 0.0.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Iterable


def dedupe_preserve_order(page_numbers: Iterable[int]) -> list[int]:
    """Return unique page numbers in order of first appearance."""
    seen: set[int] = set()
    unique: list[int] = []
    for page in page_numbers:
        page_int = int(page)
        if page_int not in seen:
            seen.add(page_int)
            unique.append(page_int)
    return unique


def hit_rate_at_k(
    retrieved_pages: Iterable[int],
    relevant_pages: Iterable[int],
    k: int = 5,
) -> float:
    """Return 1.0 if any relevant page is in the first ``k`` unique pages."""
    if k <= 0:
        raise ValueError("k must be positive.")
    rel_set = {int(p) for p in relevant_pages}
    top_k = dedupe_preserve_order(retrieved_pages)[:k]
    return 1.0 if any(p in rel_set for p in top_k) else 0.0


def precision_at_k(
    retrieved_pages: Iterable[int],
    relevant_pages: Iterable[int],
    k: int = 5,
) -> float:
    """Return fraction of top ``k`` positions occupied by unique relevant pages.

    Missing results (fewer than ``k`` unique retrieved pages) count as
    non-relevant because the denominator is always ``k``.
    """
    if k <= 0:
        raise ValueError("k must be positive.")
    rel_set = {int(p) for p in relevant_pages}
    top_k = dedupe_preserve_order(retrieved_pages)[:k]
    relevant_hits = sum(1 for p in top_k if p in rel_set)
    return relevant_hits / float(k)


def reciprocal_rank(
    retrieved_pages: Iterable[int],
    relevant_pages: Iterable[int],
    k: int = 5,
) -> float:
    """Return reciprocal rank (1/rank) of the first relevant unique page."""
    if k <= 0:
        raise ValueError("k must be positive.")
    rel_set = {int(p) for p in relevant_pages}
    top_k = dedupe_preserve_order(retrieved_pages)[:k]
    for rank, page in enumerate(top_k, start=1):
        if page in rel_set:
            return 1.0 / float(rank)
    return 0.0


def compute_question_metrics(
    retrieved_pages: Iterable[int],
    relevant_pages: Iterable[int],
    k: int = 5,
) -> dict[str, Any]:
    """Compute per-question page-level retrieval metrics."""
    unique_pages = dedupe_preserve_order(retrieved_pages)
    top_k = unique_pages[:k]
    rel_set = {int(p) for p in relevant_pages}
    matched = [p for p in top_k if p in rel_set]

    return {
        "k": k,
        f"hit_rate_at_{k}": hit_rate_at_k(unique_pages, rel_set, k=k),
        f"precision_at_{k}": precision_at_k(unique_pages, rel_set, k=k),
        "reciprocal_rank": reciprocal_rank(unique_pages, rel_set, k=k),
        "matched_relevant_pages": matched,
        "unique_retrieved_pages": unique_pages,
    }


def _safe_mean(values: list[float]) -> float | None:
    if not values:
        return None
    return sum(values) / float(len(values))


def aggregate_metrics(
    records: list[dict[str, Any]],
    k: int = 5,
) -> dict[str, Any]:
    """Aggregate retrieval and latency metrics across evaluated records."""
    if not records:
        return {
            "total_questions": 0,
            f"hit_rate_at_{k}": 0.0,
            f"precision_at_{k}": 0.0,
            "mrr": 0.0,
            "avg_retrieval_latency_s": None,
            "avg_generation_latency_s": None,
            "avg_total_latency_s": None,
            "by_category": {},
        }

    hit_key = f"hit_rate_at_{k}"
    prec_key = f"precision_at_{k}"

    hits = [float(r["metrics"][hit_key]) for r in records]
    precs = [float(r["metrics"][prec_key]) for r in records]
    rrs = [float(r["metrics"]["reciprocal_rank"]) for r in records]

    ret_latencies = [
        float(r["retrieval_latency_s"])
        for r in records
        if isinstance(r.get("retrieval_latency_s"), (int, float))
    ]
    gen_latencies = [
        float(r["generation_latency_s"])
        for r in records
        if isinstance(r.get("generation_latency_s"), (int, float))
    ]
    total_latencies = [
        float(r["total_latency_s"])
        for r in records
        if isinstance(r.get("total_latency_s"), (int, float))
    ]

    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for rec in records:
        grouped[rec.get("category", "uncategorized")].append(rec)

    by_category: dict[str, dict[str, Any]] = {}
    for category, items in sorted(grouped.items()):
        by_category[category] = {
            "count": len(items),
            hit_key: round(sum(float(x["metrics"][hit_key]) for x in items) / len(items), 4),
            prec_key: round(sum(float(x["metrics"][prec_key]) for x in items) / len(items), 4),
            "mrr": round(sum(float(x["metrics"]["reciprocal_rank"]) for x in items) / len(items), 4),
        }

    avg_ret = _safe_mean(ret_latencies)
    avg_gen = _safe_mean(gen_latencies)
    avg_tot = _safe_mean(total_latencies)

    return {
        "total_questions": len(records),
        hit_key: round(sum(hits) / len(hits), 4),
        prec_key: round(sum(precs) / len(precs), 4),
        "mrr": round(sum(rrs) / len(rrs), 4),
        "avg_retrieval_latency_s": round(avg_ret, 4) if avg_ret is not None else None,
        "avg_generation_latency_s": round(avg_gen, 4) if avg_gen is not None else None,
        "avg_total_latency_s": round(avg_tot, 4) if avg_tot is not None else None,
        "by_category": by_category,
    }
