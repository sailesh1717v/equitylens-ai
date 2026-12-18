from datetime import datetime

def build_company_profile(company_data, analysis_data):
    """
    Build a structured company intelligence profile.

    company_data:
        Raw company information and financial statements
        returned by the market data service.

    analysis_data:
        Processed financial analysis from Phase 9.
    """

    if not isinstance(company_data, dict):
        raise TypeError("Company data must be a dictionary.")
    if not isinstance(analysis_data, dict):
        raise TypeError("Analysis data must be a dictionary.")

    company_info = company_data.get("profile", {})

    if not isinstance(company_info, dict):
        company_info = {}

    financial_score = analysis_data.get("financial_score")

    score_interpretation = analysis_data.get(
        "financial_score_interpretation"
    )

    profile = {
        "company_information": {
            "name": company_info.get("longName"),
            "symbol": company_info.get("symbol"),
            "sector": company_info.get("sector"),
            "industry": company_info.get("industry"),
            "country": company_info.get("country"),
            "website": company_info.get("website"),
            "currency": company_info.get("currency"),
        },

        "financial_performance": {
            "financial_score": financial_score,
            "score_interpretation": score_interpretation,
            "growth_analysis": analysis_data.get(
                "growth_analysis"
            ),
            "profitability_analysis": analysis_data.get(
                "profitability_analysis"
            ),
            "financial_health_analysis": analysis_data.get(
                "financial_health_analysis"
            ),
            "balance_sheet_analysis": analysis_data.get(
                "balance_sheet_analysis"
            ),
            "cash_flow_analysis": analysis_data.get(
                "cash_flow_analysis"
            ),
        },

        "research_metadata": {
            "generated_at": datetime.now().isoformat(),
            "data_source": "Yahoo Finance",
            "analysis_source": "EquityLens AI Financial Analysis Engine",
        },
    }

    return profile
