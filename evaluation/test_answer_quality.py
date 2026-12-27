"""Tests for context formatting, page-header hoisting, table parsing, and prompt guardrails.

Validates the Phase 2 answer-quality infrastructure without calling Ollama:
- Trailing course banners hoisted cleanly onto ``[PDF Page N | ...]`` headers.
- Course-structure table rows reconstructed with intact ``Credits`` headers and
  isolated ``MC``/``HC`` footnotes.
- Multi-page LLM context presented in ascending PDF page order while keeping
  ``selected_sources`` in relevance rank order.
- Distractor suppression on Q12 (no Java p.110), Q14 (no OS p.82), and
  Q24 (no unrelated p.3/p.130/p.32 noise).
- Prompt instructions for page isolation, exact sections, and L/T/P/C.

Usage (from project root):
    python -m evaluation.test_answer_quality
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path
from unittest.mock import patch

from core import rag_pipeline

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = PROJECT_ROOT / "evaluation" / "dataset" / "questions.json"


class TestAnswerQualityInfrastructure(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pages = {p["page_number"]: p["text"] for p in rag_pipeline.PAGES}
        with open(DATASET_PATH, "r", encoding="utf-8") as file:
            cls.questions = {item["id"]: item for item in json.load(file)}

    def test_hoisted_banners_on_bottom_anchored_syllabus_pages(self) -> None:
        expected_snippets = {
            53: ("III B. Tech I Semester", "PRINCIPLES OF MACHINE LEARNING", "Credits=3"),
            65: ("III B. Tech I Semester", "DATA WAREHOUSING AND DATA MINING LAB", "Credits=1.5"),
            68: ("III B. Tech I Semester", "DATA VISUALIZATION LAB", "Credits=1.5"),
            129: ("IV B. Tech I Semester", "EXPLAINABLE AI", "Credits=3"),
            139: ("IV B. Tech I Semester", "PROMPT ENGINEERING", "SKILL ENHANCEMENT", "Credits=2"),
        }
        for page_num, snippets in expected_snippets.items():
            banner = rag_pipeline._extract_page_banner(self.pages[page_num])
            for snippet in snippets:
                self.assertIn(
                    snippet.lower(),
                    banner.lower(),
                    f"Page {page_num} banner missing {snippet!r}; got {banner!r}",
                )

    def test_structure_table_banner_and_row_alignment(self) -> None:
        for page_num in (48, 49, 116):
            banner = rag_pipeline._extract_page_banner(self.pages[page_num])
            self.assertIn("Course Structure Table", banner)

        formatted_116 = rag_pipeline._format_page_for_context(self.pages[116])
        self.assertIn("Credits", formatted_116)
        self.assertNotIn("C\nredits", formatted_116)
        self.assertIn(
            "[Row 7] Skill Enhancement Course Prompt Engineering",
            formatted_116,
        )
        self.assertIn("L=0, T=1, P=2, Credits=2", formatted_116)
        self.assertIn("[Total] L=19, T=1, P=02, Total Credits=21", formatted_116)
        # Ensure MC/HC footnotes after [Total] are not wrapped as [Row N].
        after_total = formatted_116.split("[Total]", 1)[1]
        self.assertNotIn("[Row ", after_total)

    def test_context_orders_multi_page_pairs_ascending(self) -> None:
        for qid, expected_pair in [("Q17", (65, 68)), ("Q18", (48, 49)), ("Q25", (116, 139))]:
            context, sources = rag_pipeline.retrieve_context(self.questions[qid]["question"])
            pages = [int(s["page_number"]) for s in sources]
            p1, p2 = expected_pair
            self.assertIn(p1, pages)
            self.assertIn(p2, pages)
            pos1 = context.find(f"[PDF Page {p1}")
            pos2 = context.find(f"[PDF Page {p2}")
            self.assertTrue(0 <= pos1 < pos2, f"{qid}: expected p.{p1} before p.{p2} in context")

    def test_distractor_suppression_q12_q14_q24(self) -> None:
        _, s12 = rag_pipeline.retrieve_context(self.questions["Q12"]["question"])
        p12 = [int(s["page_number"]) for s in s12]
        self.assertIn(53, p12)
        self.assertNotIn(110, p12, f"Java distractor p.110 leaked into Q12: {p12}")

        _, s14 = rag_pipeline.retrieve_context(self.questions["Q14"]["question"])
        p14 = [int(s["page_number"]) for s in s14]
        self.assertIn(37, p14)
        self.assertNotIn(82, p14, f"OS distractor p.82 leaked into Q14: {p14}")

        _, s24 = rag_pipeline.retrieve_context(self.questions["Q24"]["question"])
        p24 = [int(s["page_number"]) for s in s24]
        self.assertIn(116, p24)
        self.assertIn(129, p24)
        self.assertLessEqual(len(p24), 3, f"Too many distractor pages in Q24: {p24}")

    def test_system_prompt_contains_core_guardrails(self) -> None:
        captured = {}

        class DummyResp:
            def raise_for_status(self) -> None:
                return None

            def json(self) -> dict:
                return {"message": {"content": "ok"}}

        def fake_post(url, json=None, timeout=None):  # noqa: A002
            captured["payload"] = json
            return DummyResp()

        with patch("core.rag_pipeline.requests.post", side_effect=fake_post):
            out = rag_pipeline.generate_answer("Test question", "[PDF Page 116]\nTest")

        self.assertEqual(out, "ok")
        sys_prompt = captured["payload"]["messages"][0]["content"]
        for phrase in [
            "STRICTLY isolate",
            "L = Lecture hours",
            "row alignment",
            "Skill Enhancement Course",
            "Course Objectives:",
            "Note:",
            "Cite the supporting PDF page number",
        ]:
            self.assertIn(phrase, sys_prompt, f"Missing guardrail phrase: {phrase!r}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
