import pytest
from unittest.mock import patch
from intelligence.business_research_service import (
    research_company_business,
    BUSINESS_RESEARCH_QUERIES,
)

MOCK_BUSINESS_JSON = """
{
    "business_overview": "Provides IT services.",
    "products_services": ["Cloud services"],
    "business_segments": ["Technology"],
    "competitive_advantages": ["Global delivery network"],
    "business_risks": ["Client concentration"],
    "revenue_sources": ["IT services"]
}
"""

MOCK_EXTRACTION = {
    "status": "success",
    "business_intelligence": MOCK_BUSINESS_JSON,
    "sources": [
        {
            "document_name": "annual_report.pdf",
            "page_number": 5,
            "company": "Infosys Limited",
            "financial_year": "FY2025",
        }
    ],
    "formatted_sources": "- annual_report.pdf, page 5",
}


@patch(
    "intelligence.business_research_service.extract_business_intelligence"
)
@patch(
    "intelligence.business_research_service.hybrid_search"
)
def test_research_company_business_success(
    mock_hybrid_search,
    mock_extractor,
):
    mock_hybrid_search.return_value = [
        {
            "text": "The company provides IT services.",
            "metadata": {
                "document_name": "annual_report.pdf",
                "page_number": 5,
            },
        }
    ]

    mock_extractor.return_value = MOCK_EXTRACTION

    result = research_company_business("Infosys Limited")

    assert result["status"] == "success"
    assert result["company"] == "Infosys Limited"
    assert result["business_intelligence"]["business_overview"] == (
        "Provides IT services."
    )
    assert result["retrieved_document_count"] == 1
    assert len(result["sources"]) == 1

    # Six retrieval searches, but only one LLM extraction.
    assert mock_hybrid_search.call_count == 6
    assert mock_extractor.call_count == 1


@patch(
    "intelligence.business_research_service.extract_business_intelligence"
)
@patch(
    "intelligence.business_research_service.hybrid_search"
)
def test_duplicate_documents_are_removed(
    mock_hybrid_search,
    mock_extractor,
):
    document = {
        "text": "The company provides IT services.",
        "metadata": {
            "document_name": "annual_report.pdf",
            "page_number": 5,
        },
    }

    mock_hybrid_search.return_value = [document]
    mock_extractor.return_value = MOCK_EXTRACTION

    result = research_company_business("Infosys Limited")

    assert result["retrieved_document_count"] == 1
    mock_extractor.assert_called_once()


@patch(
    "intelligence.business_research_service.extract_business_intelligence"
)
@patch(
    "intelligence.business_research_service.hybrid_search"
)
def test_no_retrieved_documents(
    mock_hybrid_search,
    mock_extractor,
):
    mock_hybrid_search.return_value = []

    result = research_company_business("Infosys Limited")

    assert result["status"] == "insufficient_evidence"
    assert result["business_intelligence"] is None
    assert result["retrieved_document_count"] == 0
    mock_extractor.assert_not_called()

def test_empty_company():
    with pytest.raises(ValueError):
        research_company_business("")

def test_invalid_top_k():
    with pytest.raises(ValueError):
        research_company_business(
            company="Infosys Limited",
            top_k=0,
        )

def test_invalid_top_k_type():
    with pytest.raises(ValueError):
        research_company_business(
            company="Infosys Limited",
            top_k=2.5,
        )
