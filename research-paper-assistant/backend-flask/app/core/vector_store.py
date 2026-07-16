"""
Wraps two local, persistent ChromaDB collections:
  - "limitations":  one vector per extracted limitation statement, used by
                    the Common Limitations clustering feature.
  - "paper_chunks": one vector per text chunk of each paper, used by the
                    "Chat with your papers" retrieval-augmented generation
                    feature to find the most relevant passages for a
                    question before asking the LLM.

Uses ChromaDB's PersistentClient - a zero-setup, on-disk vector database
(no separate server process required), consistent with the rest of this
project's "no external services needed to run" philosophy.
"""

import numpy as np
import chromadb
from app.config import VECTOR_DB_DIR

_client = None
_limitations_collection = None
_chunks_collection = None


def _get_client():
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=VECTOR_DB_DIR)
    return _client


def get_collection():
    global _limitations_collection
    if _limitations_collection is None:
        _limitations_collection = _get_client().get_or_create_collection(
            name="limitations",
            metadata={"hnsw:space": "cosine"},
        )
    return _limitations_collection


def get_chunks_collection():
    global _chunks_collection
    if _chunks_collection is None:
        _chunks_collection = _get_client().get_or_create_collection(
            name="paper_chunks",
            metadata={"hnsw:space": "cosine"},
        )
    return _chunks_collection


# ---- Limitations (Common Limitations clustering feature) ----

def add_limitation_vector(limitation_id: int, paper_id: int, statement: str, embedding: list):
    collection = get_collection()
    collection.upsert(
        ids=[str(limitation_id)],
        embeddings=[embedding],
        metadatas=[{"paper_id": paper_id, "statement": statement}],
        documents=[statement],
    )


def get_vectors_for_papers(paper_ids: list) -> dict:
    collection = get_collection()
    result = collection.get(
        where={"paper_id": {"$in": list(paper_ids)}},
        include=["embeddings", "metadatas", "documents"],
    )
    return result


def delete_vectors_for_paper(paper_id: int):
    collection = get_collection()
    collection.delete(where={"paper_id": paper_id})


# ---- Paper chunks (Chat with your papers / RAG feature) ----

def add_chunk_vector(chunk_id: int, paper_id: int, content: str, embedding: list):
    collection = get_chunks_collection()
    collection.upsert(
        ids=[f"chunk-{chunk_id}"],
        embeddings=[embedding],
        metadatas=[{"paper_id": paper_id, "chunk_id": chunk_id}],
        documents=[content],
    )


def query_relevant_chunks(paper_ids: list, query_embedding: list, top_k: int = 6) -> list:
    """
    Returns the top_k most similar chunks (across the given papers) to the
    query embedding, each as {"content": str, "paper_id": int, "distance": float}.
    Lower distance = more similar (cosine distance).
    """
    collection = get_chunks_collection()

    # Chroma's query() needs n_results <= total items in the filtered set,
    # so fetch the actual count first to avoid an error on small libraries.
    available = collection.get(
        where={"paper_id": {"$in": list(paper_ids)}},
        include=[],
    )
    total_available = len(available.get("ids", []))
    if total_available == 0:
        return []

    n_results = min(top_k, total_available)

    result = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        where={"paper_id": {"$in": list(paper_ids)}},
        include=["documents", "metadatas", "distances"],
    )

    chunks = []
    documents = result.get("documents", [[]])[0]
    metadatas = result.get("metadatas", [[]])[0]
    distances = result.get("distances", [[]])[0]

    for doc, meta, dist in zip(documents, metadatas, distances):
        chunks.append({"content": doc, "paper_id": meta["paper_id"], "distance": dist})

    return chunks


def delete_chunks_for_paper(paper_id: int):
    collection = get_chunks_collection()
    collection.delete(where={"paper_id": paper_id})
