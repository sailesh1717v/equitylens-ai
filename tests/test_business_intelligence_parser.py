import pytest
from intelligence.business_intelligence_parser import (
    parse_business_intelligence,
)

VALID_RESPONSE = """
{
    "business_overview": "Provides IT consulting services.",
    "products_services": ["Cloud services", "IT consulting"],
    "business_segments": ["Technology"],
    "competitive_advantages": ["Global delivery network"],
    "business_risks": ["Client concentration"],
    "revenue_sources": ["IT services"]
}
"""

def test_parse_valid_business_intelligence():
    result = parse_business_intelligence(
        VALID_RESPONSE,
        sources=["Annual Report FY2025, page 10"],
    )

    assert result["business_overview"] == (
        "Provides IT consulting services."
    )
    assert result["products_services"] == [
        "Cloud services",
        "IT consulting",
    ]
    assert result["business_risks"] == [
        "Client concentration"
    ]
    assert result["source_documents"] == [
        "Annual Report FY2025, page 10"
    ]

def test_invalid_json():
    with pytest.raises(ValueError):
        parse_business_intelligence("This is not JSON")

def test_missing_required_field():
    response = """
    {
        "business_overview": "IT company",
        "products_services": []
    }
    """

    with pytest.raises(ValueError):
        parse_business_intelligence(response)

def test_invalid_field_type():
    response = """
    {
        "business_overview": 123,
        "products_services": [],
        "business_segments": [],
        "competitive_advantages": [],
        "business_risks": [],
        "revenue_sources": []
    }
    """

    with pytest.raises(TypeError):
        parse_business_intelligence(response)

def test_empty_response():
    with pytest.raises(ValueError):
        parse_business_intelligence("")
