from retrieval.bm25_retriever import search_documents_bm25
from retrieval.retriever import search_documents
from retrieval.query_rewriter import rewrite_query
from retrieval.reranker import rerank_documents

def reciprocal_rank_fusion(
    bm25_results,
    vector_results,
    top_k=3,
    rrf_k=60
):
    """
    Combine BM25 and vector-search rankings using RRF.
    """

    combined_results = {}

    for rank, result in enumerate(bm25_results, start=1):
        key = (
            result["metadata"]["document_name"],
            result["metadata"]["page_number"],
            result["text"]
        )

        if key not in combined_results:
            combined_results[key] = {
                "text": result["text"],
                "metadata": result["metadata"],
                "rrf_score": 0.0,
                "bm25_rank": None,
                "vector_rank": None,
                "bm25_score": None,
                "vector_distance": None
            }

        combined_results[key]["rrf_score"] += (
            1 / (rrf_k + rank)
        )

        combined_results[key]["bm25_rank"] = rank
        combined_results[key]["bm25_score"] = result["score"]

    for rank, result in enumerate(vector_results, start=1):
        key = (
            result["metadata"]["document_name"],
            result["metadata"]["page_number"],
            result["text"]
        )

        if key not in combined_results:
            combined_results[key] = {
                "text": result["text"],
                "metadata": result["metadata"],
                "rrf_score": 0.0,
                "bm25_rank": None,
                "vector_rank": None,
                "bm25_score": None,
                "vector_distance": None
            }

        combined_results[key]["rrf_score"] += (
            1 / (rrf_k + rank)
        )

        combined_results[key]["vector_rank"] = rank
        combined_results[key]["vector_distance"] = result["distance"]

    ranked_results = sorted(
        combined_results.values(),
        key=lambda result: result["rrf_score"],
        reverse=True
    )

    return ranked_results[:top_k]

def hybrid_search(
    query,
    top_k=3,
    company=None,
    financial_year=None,
    candidate_k=10,
    rrf_k=60
):
    """
    Retrieve documents using query rewriting, BM25,
    vector search, RRF and Cross-Encoder reranking.
    """

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty")
    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")
    if candidate_k <= 0:
        raise ValueError("candidate_k must be greater than zero")
    if rrf_k <= 0:
        raise ValueError("rrf_k must be greater than zero")

    rewritten_query = rewrite_query(query)

    print(f"Original Query: {query}")
    print(f"Rewritten Query: {rewritten_query}")

    bm25_results = search_documents_bm25(
        rewritten_query,
        top_k=candidate_k,
        company=company,
        financial_year=financial_year
    )

    vector_results = search_documents(
        rewritten_query,
        top_k=candidate_k,
        company=company,
        financial_year=financial_year
    )

    fused_results = reciprocal_rank_fusion(
        bm25_results,
        vector_results,
        top_k=candidate_k,
        rrf_k=rrf_k
    )

    final_results = rerank_documents(
        query,
        fused_results,
        top_k=top_k
    )

    return final_results