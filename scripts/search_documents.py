
import chromadb
from sentence_transformers import SentenceTransformer
from pathlib import Path

# Project configuration
ROOT_DIR = Path(__file__).resolve().parents[1]

VECTOR_DB_DIR = ROOT_DIR / "vectorstore" / "chroma_db"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
COLLECTION_NAME = "campusmind_documents"

TOP_K = 5


def search_documents(question: str):

    print("=" * 60)
    print("CAMPUSMIND AI - SEMANTIC SEARCH")
    print("=" * 60)

    # Step 1: Load embedding model
    print("\nLoading embedding model...")

    model = SentenceTransformer(
        MODEL_NAME,
        device="cpu"
    )

    # Step 2: Connect to existing ChromaDB
    print("Connecting to ChromaDB...")

    client = chromadb.PersistentClient(
        path=str(VECTOR_DB_DIR)
    )

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    print(f"Total stored chunks: {collection.count()}")

    # Step 3: Convert question into an embedding
    print("\nSearching for relevant information...")
    print(f"Question: {question}")

    query_embedding = model.encode(
        question,
        normalize_embeddings=True
    )

    # Step 4: Retrieve the most similar chunks
    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=min(TOP_K, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    # Step 5: Display results
    print("\n" + "=" * 60)
    print("RETRIEVED DOCUMENTS")
    print("=" * 60)

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    for index, (document, metadata, distance) in enumerate(
        zip(documents, metadatas, distances),
        start=1
    ):

        print(f"\nResult {index}")
        print("-" * 60)

        print(f"Chunk ID: {metadata['chunk_id']}")
        print(f"PDF Page: {metadata['page_number']}")
        print(f"Distance: {distance:.4f}")

        print("\nRetrieved text:")
        print(document)

    print("\n" + "=" * 60)
    print("SEARCH COMPLETED")
    print("=" * 60)


if __name__ == "__main__":

    question = input(
        "\nAsk something about the AI & DS syllabus: "
    )

    if question.strip():
        search_documents(question)
    else:
        print("Please enter a valid question.")
