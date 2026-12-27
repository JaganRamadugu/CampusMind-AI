
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT_DIR / "data" / "processed" / "pages.jsonl"
OUTPUT_FILE = ROOT_DIR / "data" / "processed" / "chunks.jsonl"

CHUNK_SIZE = 900
CHUNK_OVERLAP = 150


def split_text(text: str):
    """Split text into overlapping chunks."""

    chunks = []
    start = 0

    while start < len(text):
        end = start + CHUNK_SIZE

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - CHUNK_OVERLAP

    return chunks


def create_chunks():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Input file not found: {INPUT_FILE}"
        )

    total_chunks = 0

    print("=" * 50)
    print("CAMPUSMIND AI - TEXT CHUNKING")
    print("=" * 50)

    with open(INPUT_FILE, "r", encoding="utf-8") as input_file:
        with open(OUTPUT_FILE, "w", encoding="utf-8") as output_file:

            for line in input_file:

                page_data = json.loads(line)

                page_number = page_data["page_number"]
                page_text = page_data["text"]

                page_chunks = split_text(page_text)

                for index, chunk in enumerate(page_chunks):

                    chunk_data = {
                        "chunk_id": f"page_{page_number}_chunk_{index + 1}",
                        "page_number": page_number,
                        "text": chunk
                    }

                    output_file.write(
                        json.dumps(
                            chunk_data,
                            ensure_ascii=False
                        ) + "\n"
                    )

                    total_chunks += 1

                print(
                    f"Page {page_number}: "
                    f"{len(page_chunks)} chunks"
                )

    print("\n" + "=" * 50)
    print("CHUNKING COMPLETED")
    print("=" * 50)

    print(f"Total chunks: {total_chunks}")
    print(f"Chunk size: {CHUNK_SIZE}")
    print(f"Overlap: {CHUNK_OVERLAP}")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    create_chunks()
