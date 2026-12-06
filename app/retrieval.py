from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .document_loader import PolicyChunk

class PolicyRetriever:
    """Small in-memory TF-IDF retriever; no hosted vector database required."""
    def __init__(self, chunks: list[PolicyChunk]):
        self.chunks = chunks
        self.vectorizer = TfidfVectorizer(
            lowercase=True, stop_words="english", ngram_range=(1, 2),
            sublinear_tf=True
        )
        self.matrix = self.vectorizer.fit_transform(
            [f"{c.heading} {c.text}" for c in chunks]
        )

    def search(self, question: str, top_k: int = 5):
        query = self.vectorizer.transform([question])
        scores = cosine_similarity(query, self.matrix).ravel()
        order = scores.argsort()[::-1][:top_k]
        return [(self.chunks[i], float(scores[i])) for i in order if scores[i] > 0]
