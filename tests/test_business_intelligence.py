import pytest
from intelligence.business_intelligence import (
    build_business_intelligence,
)

def test_build_business_intelligence():
    result = build_business_intelligence(
        business_overview="Provides IT consulting and software services.",
        products_services=["IT Consulting", "Cloud Services"],
        business_segments=["Consulting", "Cloud"],
        competitive_advantages=["Global delivery network"],
        business_risks=["Client concentration"],
        revenue_sources=["IT services"],
        source_documents=["Annual Report FY2025"],
    )

    assert result["business_overview"] is not None
    assert len(result["products_services"]) == 2
    assert len(result["business_segments"]) == 2
    assert result["business_risks"] == ["Client concentration"]
    assert result["source_documents"] == ["Annual Report FY2025"]

def test_missing_information():
    result = build_business_intelligence()

    assert result["business_overview"] is None
    assert result["products_services"] == []
    assert result["business_segments"] == []
    assert result["business_risks"] == []
    assert result["revenue_sources"] == []

def test_research_metadata():
    result = build_business_intelligence()

    assert "generated_at" in result["research_metadata"]
    assert result["research_metadata"]["status"] == "structured"

def test_invalid_list_input():
    with pytest.raises(TypeError):
        build_business_intelligence(products_services="Cloud Services")

def test_invalid_list_item_type():
    with pytest.raises(TypeError):
        build_business_intelligence(
            products_services=["Cloud Services", 123]
        )

def test_invalid_overview_type():
    with pytest.raises(TypeError):
        build_business_intelligence(
            business_overview=123
        )