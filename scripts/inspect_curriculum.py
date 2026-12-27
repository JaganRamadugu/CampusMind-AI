
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES_FILE = ROOT / "data" / "processed" / "pages.jsonl"

search_terms = [
    "Professional Elective",
    "Professional Elective-IV",
    "Professional Elective-V",
    "Generative AI",
]

print("=" * 70)
print("CAMPUSMIND AI - PDF EXTRACTION INSPECTION")
print("=" * 70)

with open(PAGES_FILE, "r", encoding="utf-8") as file:
    for line in file:
        page = json.loads(line)

        page_number = page.get("page_number")
        page_text = page.get("text", "")

        normalized = re.sub(r"\s+", " ", page_text).lower()

        matched_terms = [
            term for term in search_terms
            if term.lower() in normalized
        ]

        if matched_terms:
            print(f"\n{'=' * 70}")
            print(f"PDF PAGE: {page_number}")
            print(f"MATCHES: {', '.join(matched_terms)}")
            print("=" * 70)

            for term in matched_terms:
                position = normalized.find(term.lower())
                start = max(0, position - 350)
                end = min(len(normalized), position + 1200)

                print(f"\n--- Context for: {term} ---")
                print(normalized[start:end])
