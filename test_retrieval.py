
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "chroma_db"

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

client = chromadb.PersistentClient(path=str(DB_DIR))
collection = client.get_collection("company_policies")

questions = [
    "How many days of annual leave does an employee receive?",
    "When is a medical certificate required for sick leave?",
    "How many days must hybrid employees work from the office?",
    "How much advance notice is required for international business travel?",
    "What is the deadline for submitting expense claims?",
    "What should an employee do if their work laptop is lost?",
    "What is the yearly training and development budget?",
    "How much paternity leave does an employee receive?",
    "Can an employee accept a gift worth NGN 25,000 from a supplier?",
    "What is the hotel spending limit for domestic business travel?",
    "Can I keep a supplier gift worth NGN 25,000, and what must I do?",
]

print(f"Indexed sections: {collection.count()}\n")

for question in questions:
    query_embedding = model.encode(
        [question],
        normalize_embeddings=True,
    ).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=3,
        include=["metadatas", "distances"],
    )

    print("=" * 75)
    print("QUESTION:", question)
    print("TOP MATCHES:")

    for metadata, distance in zip(
        results["metadatas"][0],
        results["distances"][0],
    ):
        similarity = 1 - distance

        print(
            f"- {metadata['doc_id']} "
            f"| Section {metadata['section']} "
            f"| Similarity: {similarity:.3f}"
        )

print("\nRetrieval test completed.")
