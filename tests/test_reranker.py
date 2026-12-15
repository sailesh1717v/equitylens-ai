import pytest
from retrieval import reranker

class FakeReranker:
    def predict(self, pairs):
        return [-2.0, -0.5, -1.0]

def make_document(page):
    return {
        "text": f"Financial information from page {page}",
        "metadata": {"page_number": page}
    }

def test_reranker_sorts_by_relevance(monkeypatch):
    monkeypatch.setattr(
        reranker,
        "reranker_model",
        FakeReranker()
    )

    documents = [
        make_document(1),
        make_document(2),
        make_document(3)
    ]

    results = reranker.rerank_documents(
        "operating profit",
        documents
    )

    assert results[0]["metadata"]["page_number"] == 2
    assert results[1]["metadata"]["page_number"] == 3
    assert results[2]["metadata"]["page_number"] == 1

def test_reranker_returns_top_k(monkeypatch):
    monkeypatch.setattr(
        reranker,
        "reranker_model",
        FakeReranker()
    )

    documents = [
        make_document(1),
        make_document(2),
        make_document(3)
    ]

    results = reranker.rerank_documents(
        "operating profit",
        documents,
        top_k=2
    )

    assert len(results) == 2

def test_reranker_adds_scores(monkeypatch):
    monkeypatch.setattr(
        reranker,
        "reranker_model",
        FakeReranker()
    )

    documents = [
        make_document(1),
        make_document(2),
        make_document(3)
    ]

    results = reranker.rerank_documents(
        "operating profit",
        documents
    )

    assert all("rerank_score" in result for result in results)

def test_reranker_handles_empty_documents():
    results = reranker.rerank_documents(
        "operating profit",
        []
    )

    assert results == []

def test_reranker_rejects_empty_query():
    with pytest.raises(ValueError):
        reranker.rerank_documents("", [make_document(1)])

def test_reranker_rejects_invalid_top_k():
    with pytest.raises(ValueError):
        reranker.rerank_documents(
            "operating profit",
            [make_document(1)],
            top_k=0
        )
