from typing import Any
import chromadb
from chromadb.utils import embedding_functions

CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "studymate_notes"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def _get_client() -> chromadb.PersistentClient:
    return chromadb.PersistentClient(path=CHROMA_PATH)


def _get_embedding_function() -> embedding_functions.SentenceTransformerEmbeddingFunction:
    return embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name=EMBEDDING_MODEL
    )


def reset_collection() -> None:
    """Clear/reset the ChromaDB collection when a new PDF is uploaded."""
    client = _get_client()
    try:
        client.delete_collection(name=COLLECTION_NAME)
    except Exception:
        pass
    client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=_get_embedding_function(),
    )


def add_chunks(chunks: list[dict[str, Any]]) -> int:
    """Store text chunks and their metadata in ChromaDB."""
    if not chunks:
        return 0
    client = _get_client()
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=_get_embedding_function(),
    )
    ids = [f"chunk_{i}" for i in range(len(chunks))]
    documents = [c["text"] for c in chunks]
    metadatas = [c["metadata"] for c in chunks]

    collection.add(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
    )
    return len(chunks)


def similarity_search(query: str, k: int = 4) -> list[dict[str, Any]]:
    """Return top-k most relevant chunks with page numbers and source metadata."""
    client = _get_client()
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=_get_embedding_function(),
    )
    count = collection.count()
    if count == 0:
        return []

    results = collection.query(
        query_texts=[query],
        n_results=min(k, count),
    )

    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]

    retrieved: list[dict[str, Any]] = []
    for doc, meta in zip(docs, metas):
        retrieved.append(
            {
                "text": doc,
                "page": meta.get("page"),
                "source": meta.get("source"),
            }
        )
    return retrieved
