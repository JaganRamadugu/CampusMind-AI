"""Regression tests for multi-page retrieval and table formatting fixes.

Covers the five benchmark problems investigated (Q02, Q15, Q17, Q18, Q25)
plus additional multi-page and structural cases (Q03, Q19, Q24) and
source schema/deduplication guarantees.

Usage (from project root):
    python -m evaluation.test_retrieval_regression
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from core import rag_pipeline

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = PROJECT_ROOT / "evaluation" / "dataset" / "questions.json"


def _load_questions_by_id() -> dict[str, dict]:
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        return {item["id"]: item for item in json.load(file)}


class TestRetrievalRegressions(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.questions = _load_questions_by_id()

    def _retrieve_pages(self, qid: str) -> tuple[str, list[dict], list[int]]:
        question = self.questions[qid]["question"]
        context, sources = rag_pipeline.retrieve_context(question)
        pages = [int(s["page_number"]) for s in sources]
        return context, sources, pages

    def test_q02_retrieves_both_iii_year_semesters(self) -> None:
        _, sources, pages = self._retrieve_pages("Q02")
        self.assertIn(48, pages, f"Q02 missing page 48; got {pages}")
        self.assertIn(49, pages, f"Q02 missing page 49; got {pages}")
        self._assert_valid_sources(sources)

    def test_q15_retrieves_both_python_lab_pages(self) -> None:
        _, sources, pages = self._retrieve_pages("Q15")
        self.assertIn(39, pages, f"Q15 missing page 39 (NumPy); got {pages}")
        self.assertIn(40, pages, f"Q15 missing page 40 (preprocessing); got {pages}")
        self._assert_valid_sources(sources)

    def test_q17_retrieves_both_lab_pages(self) -> None:
        _, sources, pages = self._retrieve_pages("Q17")
        self.assertIn(65, pages, f"Q17 missing page 65 (DWDM Lab); got {pages}")
        self.assertIn(68, pages, f"Q17 missing page 68 (Data Viz Lab); got {pages}")
        self._assert_valid_sources(sources)

    def test_q18_retrieves_both_pe1_and_pe2_pages(self) -> None:
        _, sources, pages = self._retrieve_pages("Q18")
        self.assertIn(48, pages, f"Q18 missing page 48 (PE-I); got {pages}")
        self.assertIn(49, pages, f"Q18 missing page 49 (PE-II); got {pages}")
        self._assert_valid_sources(sources)

    def test_q25_retrieves_structure_and_objectives_pages(self) -> None:
        context, sources, pages = self._retrieve_pages("Q25")
        self.assertIn(116, pages, f"Q25 missing page 116 (structure table); got {pages}")
        self.assertIn(139, pages, f"Q25 missing page 139 (Prompt Eng objectives); got {pages}")
        self.assertIn("Skill Enhancement Course", context)
        self.assertIn("L=0, T=1, P=2, Credits=2", context)
        self._assert_valid_sources(sources)

    def test_q03_ranks_iv_year_ii_sem_structure_page_first(self) -> None:
        _, sources, pages = self._retrieve_pages("Q03")
        self.assertTrue(pages, "Q03 returned no pages")
        self.assertIn(pages[0], {117, 144}, f"Q03 top page should be 117 or 144; got {pages}")
        self._assert_valid_sources(sources)

    def test_q19_retrieves_deep_learning_semester_and_syllabus(self) -> None:
        _, sources, pages = self._retrieve_pages("Q19")
        self.assertIn(49, pages, f"Q19 missing page 49; got {pages}")
        self.assertIn(77, pages, f"Q19 missing page 77; got {pages}")
        self._assert_valid_sources(sources)

    def test_q24_retrieves_explainable_ai_elective_and_syllabus(self) -> None:
        _, sources, pages = self._retrieve_pages("Q24")
        self.assertIn(116, pages, f"Q24 missing page 116; got {pages}")
        self.assertIn(129, pages, f"Q24 missing page 129; got {pages}")
        self._assert_valid_sources(sources)

    def _assert_valid_sources(self, sources: list[dict]) -> None:
        self.assertLessEqual(len(sources), rag_pipeline.TOP_K)
        pages = [int(s["page_number"]) for s in sources]
        self.assertEqual(len(pages), len(set(pages)), f"Duplicate pages in sources: {pages}")
        for src in sources:
            self.assertIn(src["source_type"], {"keyword", "semantic"})
            self.assertIn("chunk_id", src)
            self.assertIn("text", src)
            self.assertTrue(str(src["text"]).strip())


if __name__ == "__main__":
    unittest.main(verbosity=2)
