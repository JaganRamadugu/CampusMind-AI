"""Generate and summarize the manual answer review spreadsheet (CSV).

Manual scores are intentionally left blank until reviewed by a human grader so
the framework never assumes an LLM-generated answer is correct automatically.

Usage (from project root):
    python -m evaluation.review_answers
    python -m evaluation.review_answers --summarize
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RESULTS_DIR = PROJECT_ROOT / "evaluation" / "results"
DEFAULT_BASELINE_PATH = DEFAULT_RESULTS_DIR / "baseline_results.json"
DEFAULT_HYBRID_PATH = DEFAULT_RESULTS_DIR / "hybrid_results.json"
DEFAULT_CSV_PATH = DEFAULT_RESULTS_DIR / "answer_review.csv"

CSV_COLUMNS = [
    "id",
    "category",
    "question",
    "expected_answer",
    "expected_facts",
    "relevant_pages",
    "baseline_answer",
    "baseline_citations",
    "hybrid_answer",
    "hybrid_citations",
    "manual_baseline_correctness_score",
    "manual_baseline_citation_accuracy_score",
    "manual_hybrid_correctness_score",
    "manual_hybrid_citation_accuracy_score",
    "reviewer_notes",
]


def _format_citations(citations: list[dict[str, Any]]) -> str:
    if not citations:
        return ""
    parts = []
    for c in citations:
        page = c.get("page_number", "?")
        ctype = c.get("source_type", "unknown")
        cid = c.get("chunk_id", "")
        parts.append(f"p.{page} ({ctype}:{cid})" if cid else f"p.{page} ({ctype})")
    return "; ".join(parts)


def generate_answer_review_csv(
    baseline_path: Path = DEFAULT_BASELINE_PATH,
    hybrid_path: Path = DEFAULT_HYBRID_PATH,
    output_path: Path = DEFAULT_CSV_PATH,
) -> Path:
    """Create ``answer_review.csv`` with empty manual review score columns."""
    with open(baseline_path, "r", encoding="utf-8") as file:
        baseline_data = json.load(file)
    with open(hybrid_path, "r", encoding="utf-8") as file:
        hybrid_data = json.load(file)

    base_by_id = {r["id"]: r for r in baseline_data.get("results", [])}
    hyb_by_id = {r["id"]: r for r in hybrid_data.get("results", [])}
    all_ids = list(dict.fromkeys(list(base_by_id.keys()) + list(hyb_by_id.keys())))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=CSV_COLUMNS)
        writer.writeheader()

        for qid in all_ids:
            b = base_by_id.get(qid, {})
            h = hyb_by_id.get(qid, {})
            ref = h or b

            facts = ref.get("expected_facts", [])
            rel_pages = ref.get("relevant_pages", [])

            writer.writerow({
                "id": qid,
                "category": ref.get("category", ""),
                "question": ref.get("question", ""),
                "expected_answer": ref.get("expected_answer", ""),
                "expected_facts": " | ".join(str(f) for f in facts),
                "relevant_pages": ", ".join(str(p) for p in rel_pages),
                "baseline_answer": b.get("answer") or "",
                "baseline_citations": _format_citations(b.get("citations", [])),
                "hybrid_answer": h.get("answer") or "",
                "hybrid_citations": _format_citations(h.get("citations", [])),
                "manual_baseline_correctness_score": "",
                "manual_baseline_citation_accuracy_score": "",
                "manual_hybrid_correctness_score": "",
                "manual_hybrid_citation_accuracy_score": "",
                "reviewer_notes": "",
            })

    return output_path


def _parse_float(value: str) -> float | None:
    text = (value or "").strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def summarize_review_csv(csv_path: Path = DEFAULT_CSV_PATH) -> None:
    """Print aggregate statistics from manually filled review scores."""
    if not csv_path.exists():
        raise SystemExit(f"Review CSV not found: {csv_path}")

    with open(csv_path, "r", encoding="utf-8", newline="") as csvfile:
        rows = list(csv.DictReader(csvfile))

    score_fields = [
        "manual_baseline_correctness_score",
        "manual_baseline_citation_accuracy_score",
        "manual_hybrid_correctness_score",
        "manual_hybrid_citation_accuracy_score",
    ]

    print(f"\nAnswer Review Summary ({len(rows)} rows) — {csv_path}")
    print("-" * 60)
    for field in score_fields:
        vals = [v for r in rows if (v := _parse_float(r.get(field, ""))) is not None]
        if vals:
            avg = sum(vals) / len(vals)
            print(f"{field:<42} n={len(vals):<3} avg={avg:.4f}")
        else:
            print(f"{field:<42} n=0   (not yet reviewed)")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build or summarize the manual answer review CSV."
    )
    parser.add_argument(
        "--summarize",
        action="store_true",
        help="Summarize completed manual scores instead of overwriting answer_review.csv.",
    )
    parser.add_argument(
        "--baseline",
        type=Path,
        default=DEFAULT_BASELINE_PATH,
    )
    parser.add_argument(
        "--hybrid",
        type=Path,
        default=DEFAULT_HYBRID_PATH,
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_CSV_PATH,
    )
    args = parser.parse_args()

    if args.summarize:
        summarize_review_csv(args.output)
        return

    if not args.baseline.exists() or not args.hybrid.exists():
        raise SystemExit(
            "Baseline or hybrid results not found. Run `python -m evaluation.evaluate` first."
        )

    out = generate_answer_review_csv(
        baseline_path=args.baseline,
        hybrid_path=args.hybrid,
        output_path=args.output,
    )
    print(f"Saved answer review CSV: {out}")


if __name__ == "__main__":
    main()
