
from pathlib import Path
from dotenv import load_dotenv

from app.vector_store import PolicyVectorStore
from app.rag_answering import answer_with_gemini

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

store = PolicyVectorStore(
    chunks=[],
    persist_dir=BASE_DIR / "chroma_db",
    rebuild=False,
)

question = "A supplier sent me a gift worth NGN 25,000. Can I keep it?"

retrieved = store.search(question, top_k=8)

print("\nRETRIEVED POLICY SECTIONS:")
for chunk, score in retrieved:
    print(
        f"{chunk.doc_id} | Section {chunk.section} "
        f"| Score: {score:.3f}"
    )

print("\nGEMINI RESPONSE:")
result = answer_with_gemini(question, retrieved)
print(result)
