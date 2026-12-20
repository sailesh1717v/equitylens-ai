def compare_companies(company_profiles):
    """
    Compare companies using their Phase 9 financial analysis
    and financial scoring results.
    """

    if not isinstance(company_profiles, list):
        raise TypeError("company_profiles must be a list.")

    comparison = []

    for profile in company_profiles:
        if not isinstance(profile, dict):
            continue

        company_info = profile.get("company_information", {})
        financial_data = profile.get("financial_performance", {})

        if not isinstance(company_info, dict):
            company_info = {}

        if not isinstance(financial_data, dict):
            financial_data = {}

        
        comparison.append({
            "company_name": company_info.get("name", "Unknown"),
            "symbol": company_info.get("symbol", "N/A"),

            "revenue_growth": financial_data.get("revenue_growth"),
            "profit_growth": financial_data.get("profit_growth"),
            "profitability": financial_data.get("profitability"),
            "financial_health": financial_data.get("financial_health"),

            "financial_score": financial_data.get("financial_score"),
            "data_coverage_pct": financial_data.get("data_coverage_pct"),

            "category_scores": financial_data.get("category_scores", {}),
            "strengths": financial_data.get("strengths", []),
            "weaknesses": financial_data.get("weaknesses", []),

            "growth_analysis": financial_data.get("growth_analysis", []),
            "profitability_analysis": financial_data.get("profitability_analysis", []),
            "financial_health_analysis": financial_data.get("financial_health_analysis", []),
            "balance_sheet_analysis": financial_data.get("balance_sheet_analysis", []),
            "cash_flow_analysis": financial_data.get("cash_flow_analysis", []),
        })

    comparison.sort(
        key=lambda company: (
            company["financial_score"]
            if isinstance(company["financial_score"], (int, float))
            else -1
        ),
        reverse=True,
    )

    return {
        "companies_compared": len(comparison),
        "comparison_results": comparison,
        "ranking_basis": "Financial score, descending",
        "note": (
            "Financial scores are heuristic indicators, "
            "not investment recommendations."
        ),
    }
