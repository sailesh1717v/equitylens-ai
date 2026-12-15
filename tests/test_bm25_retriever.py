import pytest
from retrieval import bm25_retriever

class FakeCollection:
    def __init__(self, documents=None, metadatas=None):
        self.documents = documents or []
        self.metadatas = metadatas or []
        self.last_query_args = None

    def count(self):
        return len(self.documents)

    def get(self, **kwargs):
        self.last_query_args = kwargs

        return {
            "ids": [f"id_{i}" for i in range(len(self.documents))],
            "documents": self.documents,
            "metadatas": self.metadatas
        }


def create_fake_collection():
    return FakeCollection(
        documents=[
            "operatingprofit increased during the year",
            "cash balance and total assets",
            "revenue growth and sales performance"
        ],
        metadatas=[
            {
                "company": "Infosys Limited",
                "financial_year": "FY2025",
                "page_number": 3
            },
            {
                "company": "Infosys Limited",
                "financial_year": "FY2025",
                "page_number": 4
            },
            {
                "company": "TCS",
                "financial_year": "FY2024",
                "page_number": 2
            }
        ]
    )

def test_bm25_returns_matching_document(monkeypatch):
    fake_collection = create_fake_collection()
    monkeypatch.setattr(
        bm25_retriever, "collection", fake_collection
    )

    results = bm25_retriever.search_documents_bm25(
        "operatingprofit",
        top_k=3
    )

    assert len(results) >= 1
    assert results[0]["metadata"]["page_number"] == 3
    assert results[0]["score"] > 0

def test_company_and_year_filters(monkeypatch):
    fake_collection = create_fake_collection()
    monkeypatch.setattr(
        bm25_retriever, "collection", fake_collection
    )

    bm25_retriever.search_documents_bm25(
        "operatingprofit",
        company="Infosys Limited",
        financial_year="FY2025"
    )

    assert fake_collection.last_query_args["where"] == {
        "$and": [
            {"company": {"$eq": "Infosys Limited"}},
            {"financial_year": {"$eq": "FY2025"}}
        ]
    }

def test_empty_query():
    with pytest.raises(ValueError):
        bm25_retriever.search_documents_bm25("")

def test_whitespace_query():
    with pytest.raises(ValueError):
        bm25_retriever.search_documents_bm25("   ")

def test_invalid_top_k():
    with pytest.raises(ValueError):
        bm25_retriever.search_documents_bm25(
            "operatingprofit",
            top_k=0
        )

def test_empty_collection(monkeypatch):
    fake_collection = FakeCollection()
    monkeypatch.setattr(
        bm25_retriever, "collection", fake_collection
    )

    results = bm25_retriever.search_documents_bm25(
        "operatingprofit"
    )

    assert results == []

def test_no_matching_documents(monkeypatch):
    fake_collection = FakeCollection(
        documents=["cash balance and total assets"],
        metadatas=[
            {
                "company": "Infosys Limited",
                "financial_year": "FY2025",
                "page_number": 4
            }
        ]
    )

    monkeypatch.setattr(
        bm25_retriever, "collection", fake_collection
    )

    results = bm25_retriever.search_documents_bm25(
        "operatingprofit"
    )

    assert results == []
