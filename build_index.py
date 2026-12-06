
from pathlib import Path

from app.document_loader import load_policy_chunks
from app.vector_store import PolicyVectorStore

BASE_DIR = Path(__file__).resolve().parent
POLICY_DIR = BASE_DIR / "policies"
VECTOR_DB_DIR = BASE_DIR / "chroma_db"

chunks = load_policy_chunks(POLICY_DIR)

if not chunks:
    raise RuntimeError("No policy sections found.")

print(f"Loading {len(chunks)} policy sections...")

store = PolicyVectorStore(
    chunks=chunks,
    persist_dir=VECTOR_DB_DIR,
)

print(f"Successfully indexed {len(chunks)} policy sections.")
print(f"Vector database location: {VECTOR_DB_DIR}")
