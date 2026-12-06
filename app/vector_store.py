
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

from .document_loader import PolicyChunk


class PolicyVectorStore:
    """Persistent ChromaDB vector store for company policy sections."""

    def __init__(
        self,
        chunks: list[PolicyChunk],
        persist_dir: Path,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        rebuild: bool = True,
    ):
        self.persist_dir = Path(persist_dir)
        self.persist_dir.mkdir(parents=True, exist_ok=True)

        self.embedding_model = SentenceTransformer(model_name)
        self.client = chromadb.PersistentClient(
            path=str(self.persist_dir)
        )

        if rebuild:
            try:
                self.client.delete_collection("company_policies")
            except Exception:
                pass

            self.collection = self.client.create_collection(
                name="company_policies",
                metadata={"hnsw:space": "cosine"},
            )

            self.index_documents(chunks)
        else:
            self.collection = self.client.get_collection(
                "company_policies"
            )

    def index_documents(self, chunks: list[PolicyChunk]) -> None:
        if not chunks:
            raise ValueError("No policy sections were provided.")

        documents = [
            f"{chunk.heading}\n{chunk.text}"
            for chunk in chunks
        ]

        embeddings = self.embedding_model.encode(
            documents,
            normalize_embeddings=True,
        ).tolist()

        ids = [
            f"{chunk.doc_id}__section_{chunk.section}"
            for chunk in chunks
        ]

        metadatas = [
            {
                "doc_id": chunk.doc_id,
                "section": chunk.section,
                "heading": chunk.heading,
            }
            for chunk in chunks
        ]

        self.collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )

    def search(self, question: str, top_k: int = 8):
        total_documents = self.collection.count()

        if total_documents == 0:
            return []

        query_embedding = self.embedding_model.encode(
            [question],
            normalize_embeddings=True,
        ).tolist()

        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=min(top_k, total_documents),
            include=["documents", "metadatas", "distances"],
        )

        matches = []

        for document, metadata, distance in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            chunk = PolicyChunk(
                doc_id=metadata["doc_id"],
                section=str(metadata["section"]),
                heading=metadata["heading"],
                text=document.split("\n", 1)[1]
                if "\n" in document else document,
            )

            similarity = 1.0 - float(distance)
            matches.append((chunk, similarity))

        return matches
