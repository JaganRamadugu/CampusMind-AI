"""Compare baseline Semantic RAG and Hybrid RAG evaluation results.

Usage (from project root):
    python -m evaluation.compare
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from evaluation.metrics import aggregate_metrics

DEFAULT_RESULTS_DIR = PROJECT_ROOT / "evaluation" / "results"
DEFAULT_BASELINE_PATH = DEFAULT_RESULTS_DIR / "baseline_results.json"
DEFAULT_HYBRID_PATH = DEFAULT_RESULTS_DIR / "hybrid_results.json"
DEFAULT_OUTPUT_PATH = DEFAULT_RESULTS_DIR / "comparison_report.json"


def _load_json(path: Path) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def _delta(hybrid_val: float | None, baseline_val: float | None) -> float | None:
    if hybrid_val is None or baseline_val is None:
        return None
    return round(hybrid_val - baseline_val, 4)


def generate_comparison_report(
    baseline_path: Path = DEFAULT_BASELINE_PATH,
    hybrid_path: Path = DEFAULT_HYBRID_PATH,
    output_path: Path = DEFAULT_OUTPUT_PATH,
) -> dict[str, Any]:
    """Load baseline and hybrid result JSONs and write ``comparison_report.json``."""
    baseline_data = _load_json(baseline_path)
    hybrid_data = _load_json(hybrid_path)

    top_k = int(
        hybrid_data.get("metadata", {}).get(
            "top_k",
            baseline_data.get("metadata", {}).get("top_k", 5),
        )
    )
    hit_key = f"hit_rate_at_{top_k}"
    prec_key = f"precision_at_{top_k}"

    baseline_results = baseline_data.get("results", [])
    hybrid_results = hybrid_data.get("results", [])

    baseline_summary = aggregate_metrics(baseline_results, k=top_k)
    hybrid_summary = aggregate_metrics(hybrid_results, k=top_k)

    base_by_id = {r["id"]: r for r in baseline_results}
    hyb_by_id = {r["id"]: r for r in hybrid_results}
    all_ids = list(dict.fromkeys(list(base_by_id.keys()) + list(hyb_by_id.keys())))

    per_question: list[dict[str, Any]] = []
    improved_mrr = 0
    regressed_mrr = 0
    tied_mrr = 0

    for qid in all_ids:
        b = base_by_id.get(qid)
        h = hyb_by_id.get(qid)
        if b is None or h is None:
            continue

        b_rr = float(b["metrics"]["reciprocal_rank"])
        h_rr = float(h["metrics"]["reciprocal_rank"])
        diff_rr = round(h_rr - b_rr, 4)
        if diff_rr > 0:
            improved_mrr += 1
        elif diff_rr < 0:
            regressed_mrr += 1
        else:
            tied_mrr += 1

        per_question.append({
            "id": qid,
            "category": h.get("category", b.get("category", "")),
            "question": h.get("question", b.get("question", "")),
            "relevant_pages": h.get("relevant_pages", b.get("relevant_pages", [])),
            "baseline_pages": b.get("retrieved_pages", []),
            "hybrid_pages": h.get("retrieved_pages", []),
            "hybrid_source_types": h.get("source_type_counts", {}),
            "baseline_hit_rate_at_5": b["metrics"][hit_key],
            "hybrid_hit_rate_at_5": h["metrics"][hit_key],
            "baseline_precision_at_5": b["metrics"][prec_key],
            "hybrid_precision_at_5": h["metrics"][prec_key],
            "baseline_reciprocal_rank": b_rr,
            "hybrid_reciprocal_rank": h_rr,
            "mrr_delta": diff_rr,
        })

    # Per-category deltas
    categories = sorted(
        set(baseline_summary.get("by_category", {}).keys())
        | set(hybrid_summary.get("by_category", {}).keys())
    )
    category_comparison: dict[str, Any] = {}
    for cat in categories:
        bc = baseline_summary["by_category"].get(cat)
        hc = hybrid_summary["by_category"].get(cat)
        if bc and hc:
            category_comparison[cat] = {
                "count": hc["count"],
                "baseline": bc,
                "hybrid": hc,
                "delta": {
                    hit_key: _delta(hc[hit_key], bc[hit_key]),
                    prec_key: _delta(hc[prec_key], bc[prec_key]),
                    "mrr": _delta(hc["mrr"], bc["mrr"]),
                },
            }

    report: dict[str, Any] = {
        "mode": hybrid_data.get("metadata", {}).get("mode", "retrieval_only"),
        "total_questions": len(per_question),
        "top_k": top_k,
        "baseline_metadata": baseline_data.get("metadata", {}),
        "hybrid_metadata": hybrid_data.get("metadata", {}),
        "metrics": {
            "hit_rate_at_5": {
                "baseline": baseline_summary[hit_key],
                "hybrid": hybrid_summary[hit_key],
                "delta": _delta(hybrid_summary[hit_key], baseline_summary[hit_key]),
            },
            "precision_at_5": {
                "baseline": baseline_summary[prec_key],
                "hybrid": hybrid_summary[prec_key],
                "delta": _delta(hybrid_summary[prec_key], baseline_summary[prec_key]),
            },
            "mrr": {
                "baseline": baseline_summary["mrr"],
                "hybrid": hybrid_summary["mrr"],
                "delta": _delta(hybrid_summary["mrr"], baseline_summary["mrr"]),
            },
        },
        "latency_seconds": {
            "avg_retrieval_latency_s": {
                "baseline": baseline_summary["avg_retrieval_latency_s"],
                "hybrid": hybrid_summary["avg_retrieval_latency_s"],
                "delta": _delta(
                    hybrid_summary["avg_retrieval_latency_s"],
                    baseline_summary["avg_retrieval_latency_s"],
                ),
            },
            "avg_generation_latency_s": {
                "baseline": baseline_summary["avg_generation_latency_s"],
                "hybrid": hybrid_summary["avg_generation_latency_s"],
                "delta": _delta(
                    hybrid_summary["avg_generation_latency_s"],
                    baseline_summary["avg_generation_latency_s"],
                ),
            },
            "avg_total_latency_s": {
                "baseline": baseline_summary["avg_total_latency_s"],
                "hybrid": hybrid_summary["avg_total_latency_s"],
                "delta": _delta(
                    hybrid_summary["avg_total_latency_s"],
                    baseline_summary["avg_total_latency_s"],
                ),
            },
        },
        "mrr_win_loss_tie": {
            "hybrid_improved": improved_mrr,
            "hybrid_regressed": regressed_mrr,
            "tied": tied_mrr,
        },
        "by_category": category_comparison,
        "per_question": per_question,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    return report


def _fmt(val: float | None, unit: str = "") -> str:
    if val is None:
        return "N/A"
    return f"{val:.4f}{unit}"


def _fmt_delta(val: float | None, unit: str = "") -> str:
    if val is None:
        return "N/A"
    sign = "+" if val > 0 else ""
    return f"{sign}{val:.4f}{unit}"


def print_comparison_summary(report: dict[str, Any]) -> None:
    """Print a concise side-by-side comparison table."""
    m = report["metrics"]
    lat = report["latency_seconds"]
    wlt = report["mrr_win_loss_tie"]

    print("\n" + "=" * 72)
    print(f"CAMPUSMIND AI RAG COMPARISON REPORT ({report['total_questions']} questions, {report['mode']})")
    print("=" * 72)
    print(f"{'Metric':<30} {'Baseline':>12} {'Hybrid':>12} {'Delta':>12}")
    print("-" * 72)
    for label, key in [
        ("Hit Rate@5", "hit_rate_at_5"),
        ("Precision@5", "precision_at_5"),
        ("MRR", "mrr"),
    ]:
        print(
            f"{label:<30} "
            f"{_fmt(m[key]['baseline']):>12} "
            f"{_fmt(m[key]['hybrid']):>12} "
            f"{_fmt_delta(m[key]['delta']):>12}"
        )
    print("-" * 72)
    for label, key in [
        ("Avg Retrieval Latency (s)", "avg_retrieval_latency_s"),
        ("Avg Generation Latency (s)", "avg_generation_latency_s"),
        ("Avg Total Latency (s)", "avg_total_latency_s"),
    ]:
        print(
            f"{label:<30} "
            f"{_fmt(lat[key]['baseline']):>12} "
            f"{_fmt(lat[key]['hybrid']):>12} "
            f"{_fmt_delta(lat[key]['delta']):>12}"
        )
    print("-" * 72)
    print(
        f"MRR Win/Loss/Tie (Hybrid vs Baseline): "
        f"{wlt['hybrid_improved']} improved / "
        f"{wlt['hybrid_regressed']} regressed / "
        f"{wlt['tied']} tied"
    )
    print("=" * 72)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compare saved baseline and hybrid RAG evaluation JSON files."
    )
    parser.add_argument(
        "--baseline",
        type=Path,
        default=DEFAULT_BASELINE_PATH,
        help="Path to baseline_results.json.",
    )
    parser.add_argument(
        "--hybrid",
        type=Path,
        default=DEFAULT_HYBRID_PATH,
        help="Path to hybrid_results.json.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
        help="Path to save comparison_report.json.",
    )
    args = parser.parse_args()

    if not args.baseline.exists() or not args.hybrid.exists():
        raise SystemExit(
            "Baseline or hybrid results not found. Run `python -m evaluation.evaluate` first."
        )

    report = generate_comparison_report(
        baseline_path=args.baseline,
        hybrid_path=args.hybrid,
        output_path=args.output,
    )
    print_comparison_summary(report)
    print(f"Saved comparison report: {args.output}")


if __name__ == "__main__":
    main()
