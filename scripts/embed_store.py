
import json
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


# Project paths
ROOT_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT_DIR / "data" / "processed" / "chunks.jsonl"
VECTOR_DB_DIR = ROOT_DIR / "vectorstore" / "chroma_db"

VECTOR_DB_DIR.mkdir(parents=True, exist_ok=True)

# Embedding configuration
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
BATCH_SIZE = 16
COLLECTION_NAME = "campusmind_documents"


def load_chunks():
    """Load text chunks from JSONL."""

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Chunks file not found: {INPUT_FILE}"
        )

    chunks = []

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        for line in file:
            chunks.append(json.loads(line))

    return chunks


def create_vector_database():

    print("=" * 50)
    print("CAMPUSMIND AI - EMBEDDING GENERATION")
    print("=" * 50)

    # Step 1: Load chunks
    chunks = load_chunks()

    print(f"Loaded chunks: {len(chunks)}")

    if not chunks:
        raise ValueError("No chunks found.")

    # Step 2: Load embedding model
    print("\nLoading embedding model...")
    print(f"Model: {MODEL_NAME}")

    model = SentenceTransformer(
        MODEL_NAME,
        device="cpu"
    )

    print("Embedding model loaded successfully!")

    # Step 3: Initialize ChromaDB
    print("\nInitializing ChromaDB...")

    client = chromadb.PersistentClient(
        path=str(VECTOR_DB_DIR)
    )

    # Recreate collection to avoid duplicate records
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    print("ChromaDB collection created!")

    # Step 4: Generate and store embeddings
    print("\nGenerating embeddings...")

    total_chunks = len(chunks)

    for start in range(0, total_chunks, BATCH_SIZE):

        batch = chunks[start:start + BATCH_SIZE]

        texts = [item["text"] for item in batch]

        embeddings = model.encode(
            texts,
            batch_size=BATCH_SIZE,
            normalize_embeddings=True,
            show_progress_bar=False
        )

        collection.add(
            ids=[item["chunk_id"] for item in batch],
            documents=texts,
            embeddings=embeddings.tolist(),
            metadatas=[
                {
                    "page_number": item["page_number"],
                    "chunk_id": item["chunk_id"]
                }
                for item in batch
            ]
        )

        completed = min(start + BATCH_SIZE, total_chunks)

        print(
            f"Processed {completed}/{total_chunks} chunks"
        )

    # Step 5: Verify database
    stored_count = collection.count()

    print("\n" + "=" * 50)
    print("EMBEDDING GENERATION COMPLETED")
    print("=" * 50)

    print(f"Total input chunks: {total_chunks}")
    print(f"Stored embeddings: {stored_count}")
    print(f"Database location: {VECTOR_DB_DIR}")

    if stored_count == total_chunks:
        print("STATUS: All embeddings stored successfully!")
    else:
        print("STATUS: Embedding count mismatch!")


if __name__ == "__main__":
    create_vector_database()
