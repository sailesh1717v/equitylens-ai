import pytest
from intelligence.company_profile import build_company_profile

@pytest.fixture
def company_data():
    return {
        "profile": {
            "longName": "Infosys Limited",
            "symbol": "INFY.NS",
            "sector": "Technology",
            "industry": "IT Services",
            "country": "India",
            "website": "https://www.infosys.com",
            "currency": "INR",
        }
    }

@pytest.fixture
def analysis_data():
    return {
        "financial_score": {
            "overall_score": 86,
            "data_coverage_pct": 100,
        },
        "financial_score_interpretation": {
            "classification": "Strong",
            "summary": "Strong financial fundamentals.",
        },
        "growth_analysis": "growth data",
        "profitability_analysis": "profitability data",
        "financial_health_analysis": "health data",
        "balance_sheet_analysis": "balance data",
        "cash_flow_analysis": "cash flow data",
    }

def test_company_information_is_extracted(
    company_data, analysis_data
):
    result = build_company_profile(company_data, analysis_data)

    info = result["company_information"]

    assert info["name"] == "Infosys Limited"
    assert info["symbol"] == "INFY.NS"
    assert info["sector"] == "Technology"
    assert info["industry"] == "IT Services"

def test_financial_analysis_is_included(
    company_data, analysis_data
):
    result = build_company_profile(company_data, analysis_data)

    financial = result["financial_performance"]

    assert financial["financial_score"]["overall_score"] == 86
    assert financial["score_interpretation"]["classification"] == "Strong"
    assert financial["growth_analysis"] == "growth data"
    assert financial["profitability_analysis"] == "profitability data"
    assert financial["financial_health_analysis"] == "health data"
    assert financial["balance_sheet_analysis"] == "balance data"
    assert financial["cash_flow_analysis"] == "cash flow data"

def test_missing_company_information_is_handled(
    analysis_data
):
    result = build_company_profile({}, analysis_data)

    assert result["company_information"]["name"] is None
    assert result["financial_performance"]["financial_score"] is not None

def test_invalid_company_data_raises_error(analysis_data):
    with pytest.raises(TypeError):
        build_company_profile("invalid", analysis_data)

def test_invalid_analysis_data_raises_error(company_data):
    with pytest.raises(TypeError):
        build_company_profile(company_data, "invalid")

def test_research_metadata_is_created(
    company_data, analysis_data
):
    result = build_company_profile(company_data, analysis_data)

    metadata = result["research_metadata"]

    assert metadata["generated_at"]
    assert metadata["data_source"] == "Yahoo Finance"
    assert metadata["analysis_source"] == (
        "EquityLens AI Financial Analysis Engine"
    )
