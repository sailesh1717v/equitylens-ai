from datetime import datetime

def build_competitor_profile(
    company_name,
    financial_analysis=None,
    business_intelligence=None,
):
    if not isinstance(company_name, str) or not company_name.strip():
        raise ValueError("Company name cannot be empty.")
    if financial_analysis is not None and not isinstance(
        financial_analysis, dict
    ):
        raise TypeError("financial_analysis must be a dictionary.")
    if business_intelligence is not None and not isinstance(
        business_intelligence, dict
    ):
        raise TypeError("business_intelligence must be a dictionary.")

    financial_analysis = financial_analysis or {}
    business_intelligence = business_intelligence or {}

    company_information = financial_analysis.get(
        "company_information", {}
    )

    financial_performance = financial_analysis.get(
        "financial_performance", {}
    )

    return {
        "company_information": {
            "name": company_name.strip(),
            "symbol": company_information.get("symbol"),
            "sector": company_information.get("sector"),
            "industry": company_information.get("industry"),
        },
        "financial_performance": financial_performance,
        "business_intelligence": {
            "business_overview": business_intelligence.get(
                "business_overview"
            ),
            "products_services": business_intelligence.get(
                "products_services", []
            ),
            "business_segments": business_intelligence.get(
                "business_segments", []
            ),
            "competitive_advantages": business_intelligence.get(
                "competitive_advantages", []
            ),
            "business_risks": business_intelligence.get(
                "business_risks", []
            ),
            "revenue_sources": business_intelligence.get(
                "revenue_sources", []
            ),
        },
        "sources": business_intelligence.get("sources", []),
        "research_metadata": {
            "generated_at": datetime.now().isoformat(),
            "profile_type": "competitor",
        },
    }
