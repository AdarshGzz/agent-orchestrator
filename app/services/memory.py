import chromadb

from app.core.config import settings

from functools import lru_cache
from sentence_transformers import SentenceTransformer


def get_chroma_client():
    """
    Create a ChromaDB HTTP client.
    """

    return chromadb.HttpClient(
        host=settings.CHROMA_HOST,
        port=settings.CHROMA_PORT,
    )



@lru_cache(maxsize=1)
def get_embedding_model():
    """
    Load the local embedding model once per process.
    """

    return SentenceTransformer("all-MiniLM-L6-v2")


def generate_embedding(text: str) -> list[float]:
    """
    Generate a semantic embedding for text.
    """

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Text cannot be empty")

    model = get_embedding_model()

    embedding = model.encode(text)

    return embedding.tolist()