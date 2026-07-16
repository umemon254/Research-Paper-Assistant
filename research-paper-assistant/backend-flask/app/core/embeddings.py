"""
Converts a text statement into a fixed-length numeric vector for storage in
the vector database.

Deliberately uses scikit-learn's HashingVectorizer (the "hashing trick")
rather than a deep transformer embedding model (e.g. sentence-transformers).
Trade-off, stated honestly:
  - Transformer embeddings capture semantic meaning better ("small sample"
    and "limited data" would score more similar).
  - Feature hashing only captures lexical/word-overlap similarity, and
    requires no model download, no GPU, no PyTorch, and works fully offline
    with a near-instant, stateless computation per document.
For a final-year project scored on working end-to-end delivery rather than
embedding quality, this trade favors reliability. See README for more.
"""

import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer

EMBEDDING_DIM = 256

_vectorizer = HashingVectorizer(
    n_features=EMBEDDING_DIM,
    alternate_sign=False,
    norm="l2",
    stop_words="english",
)


def embed_text(text: str) -> list[float]:
    """Returns a normalized, fixed-length (EMBEDDING_DIM) vector for the given text."""
    vec = _vectorizer.transform([text])
    dense = vec.toarray()[0]
    return dense.astype(float).tolist()


def embed_texts(texts: list[str]) -> list[list[float]]:
    vecs = _vectorizer.transform(texts)
    return vecs.toarray().astype(float).tolist()
