from sentence_transformers import CrossEncoder


reranker_model = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)

def rerank_documents(query, documents, top_k=3):
    """
    Rerank retrieved document chunks using a Cross-Encoder.
    """

    if not query.strip():
        raise ValueError("Search query cannot be empty")
    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")
    if not documents:
        return []

    pairs = [
        (query, document["text"])
        for document in documents
    ]
    scores = reranker_model.predict(pairs)
    reranked_documents = []

    for document, score in zip(documents, scores):
        result = document.copy()
        result["rerank_score"] = float(score)
        reranked_documents.append(result)

    reranked_documents.sort(
        key=lambda result: result["rerank_score"],
        reverse=True
    )

    return reranked_documents[:top_k]
