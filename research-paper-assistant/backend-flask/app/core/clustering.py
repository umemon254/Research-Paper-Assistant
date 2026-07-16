"""
Clusters limitation statements (already embedded and stored in the vector
database) that are similar across papers, and ranks clusters by how many
papers/statements share that limitation - implementing the "common
limitations, most-frequent-first" feature.

Uses scikit-learn's AgglomerativeClustering with cosine distance. This is a
classic, explainable NLP clustering technique (worth naming directly in a
viva) rather than an LLM call, which keeps this feature fast, deterministic,
and free to run repeatedly.
"""

import numpy as np
from sklearn.cluster import AgglomerativeClustering
from app.core.vector_store import get_vectors_for_papers

# Cosine distance threshold below which two limitation statements are
# considered "the same limitation". Lower = stricter matching.
DISTANCE_THRESHOLD = 0.6


def cluster_limitations(paper_ids: list) -> list:
    """
    Returns a list of clusters, each:
      {
        "representative": <most central statement text>,
        "count": <number of statements in this cluster>,
        "paper_ids": [<paper_ids this limitation appears in>],
        "statements": [<all statement texts in this cluster>],
      }
    Sorted by count descending (most common limitation first).
    """
    data = get_vectors_for_papers(paper_ids)
    ids = data.get("ids", [])
    embeddings = data.get("embeddings", [])
    metadatas = data.get("metadatas", [])

    if not ids:
        return []

    if len(ids) == 1:
        meta = metadatas[0]
        return [{
            "representative": meta["statement"],
            "count": 1,
            "paper_ids": [meta["paper_id"]],
            "statements": [meta["statement"]],
        }]

    X = np.array(embeddings)

    clustering = AgglomerativeClustering(
        n_clusters=None,
        metric="cosine",
        linkage="average",
        distance_threshold=DISTANCE_THRESHOLD,
    )
    labels = clustering.fit_predict(X)

    clusters = {}
    for label, meta, vec in zip(labels, metadatas, embeddings):
        clusters.setdefault(label, []).append({"meta": meta, "vec": vec})

    results = []
    for label, items in clusters.items():
        statements = [it["meta"]["statement"] for it in items]
        paper_ids_in_cluster = sorted(set(it["meta"]["paper_id"] for it in items))

        # Representative = statement closest to the cluster's centroid
        vecs = np.array([it["vec"] for it in items])
        centroid = vecs.mean(axis=0)
        dists = np.linalg.norm(vecs - centroid, axis=1)
        representative = statements[int(np.argmin(dists))]

        results.append({
            "representative": representative,
            "count": len(items),
            "paper_ids": paper_ids_in_cluster,
            "statements": statements,
        })

    results.sort(key=lambda c: c["count"], reverse=True)
    return results
