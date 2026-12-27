
import json
import re
import pymupdf
from pathlib import Path

# Project paths
ROOT_DIR = Path(__file__).resolve().parents[1]

PDF_PATH = ROOT_DIR / "data" / "raw" / "aids_curriculum.pdf"
OUTPUT_DIR = ROOT_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "pages.jsonl"
REPORT_FILE = OUTPUT_DIR / "extraction_report.json"


def clean_text(text: str) -> str:
    """Clean extracted PDF text."""
    text = text.replace("\x00", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def extract_pdf():

    if not PDF_PATH.exists():
        raise FileNotFoundError(
            f"PDF not found: {PDF_PATH}\n"
            "Please place your PDF inside data/raw/"
        )

    pdf = pymupdf.open(PDF_PATH)

    total_pages = len(pdf)
    extracted_pages = 0
    empty_pages = []

    total_characters = 0

    print("=" * 50)
    print("CAMPUSMIND AI - PDF EXTRACTION")
    print("=" * 50)

    print(f"PDF: {PDF_PATH.name}")
    print(f"Total pages: {total_pages}")

    if total_pages < 40:
        print("WARNING: Assignment requires at least 40 pages.")

    with open(OUTPUT_FILE, "w", encoding="utf-8") as output:

        for index, page in enumerate(pdf):

            raw_text = page.get_text("text")
            text = clean_text(raw_text)

            if not text:
                empty_pages.append(index + 1)
                continue

            page_record = {
                "page_number": index + 1,
                "text": text,
                "char_count": len(text)
            }

            output.write(
                json.dumps(page_record, ensure_ascii=False) + "\n"
            )

            extracted_pages += 1
            total_characters += len(text)

            print(
                f"Page {index + 1}/{total_pages} "
                f"| {len(text)} characters"
            )

    pdf.close()

    # Generate extraction report
    report = {
        "document": PDF_PATH.name,
        "total_pages": total_pages,
        "extracted_pages": extracted_pages,
        "empty_pages": empty_pages,
        "total_characters": total_characters,
        "meets_minimum_page_requirement": total_pages >= 40
    }

    REPORT_FILE.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print("\n" + "=" * 50)
    print("EXTRACTION COMPLETED")
    print("=" * 50)

    print(f"Total pages: {total_pages}")
    print(f"Extracted pages: {extracted_pages}")
    print(f"Empty pages: {len(empty_pages)}")
    print(f"Total characters: {total_characters}")

    print(f"\nOutput: {OUTPUT_FILE}")
    print(f"Report: {REPORT_FILE}")

    if empty_pages:
        print(f"Pages needing inspection: {empty_pages}")

    if total_pages < 40:
        print("STATUS: Document does NOT meet the requirement.")

    elif extracted_pages == 0:
        print("STATUS: No extractable text. OCR may be needed.")

    else:
        print("STATUS: Page-count requirement satisfied.")


if __name__ == "__main__":
    extract_pdf()
