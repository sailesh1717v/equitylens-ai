import pytest
from retrieval import hybrid_retriever

def make_result(page, text):
    return {
        "text": text,
        "metadata": {
            "document_name": "infosys_report.pdf",
            "page_number": page
        },
        "score": 2.5,
        "distance": 0.5
    }

def test_rrf_combines_bm25_and_vector_results():
    bm25_results = [
        make_result(3, "Operating profit"),
        make_result(4, "Revenue")
    ]

    vector_results = [
        make_result(4, "Revenue"),
        make_result(3, "Operating profit")
    ]

    results = hybrid_retriever.reciprocal_rank_fusion(
        bm25_results,
        vector_results,
        top_k=2
    )

    assert len(results) == 2

    # Both pages appear in both rankings at ranks 1 and 2.
    assert results[0]["rrf_score"] == pytest.approx(
        1 / 61 + 1 / 62
    )
    assert results[1]["rrf_score"] == pytest.approx(
        1 / 61 + 1 / 62
    )

def test_rrf_merges_duplicate_documents():
    bm25_results = [
        make_result(3, "Operating profit")
    ]

    vector_results = [
        make_result(3, "Operating profit")
    ]

    results = hybrid_retriever.reciprocal_rank_fusion(
        bm25_results,
        vector_results
    )

    assert len(results) == 1
    assert results[0]["bm25_rank"] == 1
    assert results[0]["vector_rank"] == 1

def test_rrf_respects_top_k():
    bm25_results = [
        make_result(1, "Revenue"),
        make_result(2, "Profit"),
        make_result(3, "Cash")
    ]

    results = hybrid_retriever.reciprocal_rank_fusion(
        bm25_results,
        [],
        top_k=2
    )
    assert len(results) == 2

def test_rrf_handles_empty_results():
    results = hybrid_retriever.reciprocal_rank_fusion(
        [],
        []
    )
    assert results == []

def test_hybrid_search_uses_rewritten_query(monkeypatch):
    captured = {}

    def fake_rewrite(query):
        return query + " expanded"

    def fake_bm25(query, **kwargs):
        captured["bm25_query"] = query
        return [make_result(3, "Operating profit")]

    def fake_vector(query, **kwargs):
        captured["vector_query"] = query
        return [make_result(3, "Operating profit")]

    def fake_rerank(query, documents, top_k):
        captured["rerank_query"] = query
        return documents[:top_k]

    monkeypatch.setattr(
        hybrid_retriever, "rewrite_query", fake_rewrite
    )
    monkeypatch.setattr(
        hybrid_retriever, "search_documents_bm25", fake_bm25
    )
    monkeypatch.setattr(
        hybrid_retriever, "search_documents", fake_vector
    )
    monkeypatch.setattr(
        hybrid_retriever, "rerank_documents", fake_rerank
    )

    hybrid_retriever.hybrid_search(
        "operating profit",
        top_k=1
    )

    assert captured["bm25_query"] == "operating profit expanded"
    assert captured["vector_query"] == "operating profit expanded"
    assert captured["rerank_query"] == "operating profit"

def test_hybrid_search_rejects_empty_query():
    with pytest.raises(ValueError):
        hybrid_retriever.hybrid_search("")

def test_hybrid_search_rejects_invalid_parameters():
    with pytest.raises(ValueError):
        hybrid_retriever.hybrid_search(
            "operating profit",
            top_k=0
        )

    with pytest.raises(ValueError):
        hybrid_retriever.hybrid_search(
            "operating profit",
            candidate_k=0
        )

    with pytest.raises(ValueError):
        hybrid_retriever.hybrid_search(
            "operating profit",
            rrf_k=0
        )
