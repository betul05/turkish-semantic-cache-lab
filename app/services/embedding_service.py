from functools import lru_cache
import numpy as np
from sentence_transformers import SentenceTransformer
from app.config import settings

@lru_cache(maxsize=1)
def get_model() -> SentenceTransformer:
    """Load the embedding model once and reuse it."""
    return SentenceTransformer(settings.embedding_model)


def embed_text(text: str) -> list[float]:
    """Convert a text into a normalized embedding vector."""
    vector = get_model().encode(
        text,
        normalize_embeddings=True,
        convert_to_numpy=True,
    )
    return vector.tolist()

def cosine_similarity(
    first: list[float],
    second: list[float],
) -> float:
    """Calculate cosine similarity between two vectors."""
    first_vector = np.asarray(first, dtype=float)
    second_vector = np.asarray(second, dtype=float)

    if first_vector.shape != second_vector.shape:
        raise ValueError("Embedding vectors must have the same dimensions.")

    denominator = np.linalg.norm(first_vector) * np.linalg.norm(second_vector)

    if denominator == 0:
        return 0.0

    return float(np.dot(first_vector, second_vector) / denominator)
