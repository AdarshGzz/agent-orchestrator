import chromadb

from app.core.config import settings

from functools import lru_cache
from sentence_transformers import SentenceTransformer
import uuid
from datetime import datetime, timezone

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
\



MEMORY_COLLECTION_NAME = "agent_memories"

def get_memory_collection():
    """
    Retrieve or create the semantic memory collection.
    """

    client = get_chroma_client()

    return client.get_or_create_collection(
        name=MEMORY_COLLECTION_NAME,
        configuration={
            "hnsw": {
                "space": "cosine",
            }
        },
        embedding_function=None,
    )


def save_memory(
    content: str,
    source: str = "user",
) -> dict:
    """
    Save an explicit long-term memory in ChromaDB.
    """

    if not isinstance(content, str) or not content.strip():
        raise ValueError("Memory content cannot be empty")

    if len(content) > 5000:
        raise ValueError("Memory content exceeds 5000 characters")

    memory_id = str(uuid.uuid4())

    embedding = generate_embedding(content)

    collection = get_memory_collection()

    created_at = datetime.now(timezone.utc).isoformat()

    collection.add(
        ids=[memory_id],
        documents=[content.strip()],
        embeddings=[embedding],
        metadatas=[
            {
                "source": source,
                "created_at": created_at,
            }
        ],
    )

    return {
        "id": memory_id,
        "content": content.strip(),
        "source": source,
        "created_at": created_at,
    }


def search_memories(
    query: str,
    limit: int = 5,
) -> list[dict]:
    """
    Retrieve semantically relevant memories from ChromaDB.
    """

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Memory search query cannot be empty")

    if type(limit) is not int or limit < 1:
        raise ValueError("Memory search limit must be a positive integer")

    limit = min(limit, 5)

    collection = get_memory_collection()

    if collection.count() == 0:
        return []

    query_embedding = generate_embedding(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(limit, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    memories = []

    for index, memory_id in enumerate(results["ids"][0]):
        memories.append(
            {
                "id": memory_id,
                "content": results["documents"][0][index],
                "metadata": results["metadatas"][0][index],
                "distance": results["distances"][0][index],
            }
        )

    return memories
