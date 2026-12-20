def compare_businesses(company_profiles):
    """
    Compare companies using their existing business intelligence profiles.

    Args:
        company_profiles: List of competitor profiles created by
                         build_competitor_profile().

    Returns:
        Structured business comparison.
    """

    if not isinstance(company_profiles, list):
        raise TypeError("company_profiles must be a list.")

    comparison_results = []

    for profile in company_profiles:
        if not isinstance(profile, dict):
            continue

        company_info = profile.get("company_information", {})
        business_data = profile.get("business_intelligence", {})

        comparison_results.append({
            "company_name": company_info.get("name"),
            "symbol": company_info.get("symbol"),
            "business_overview": business_data.get(
                "business_overview"
            ),
            "products_services": business_data.get(
                "products_services", []
            ),
            "business_segments": business_data.get(
                "business_segments", []
            ),
            "competitive_advantages": business_data.get(
                "competitive_advantages", []
            ),
            "business_risks": business_data.get(
                "business_risks", []
            ),
            "revenue_sources": business_data.get(
                "revenue_sources", []
            ),
            "sources": profile.get("sources", []),
        })

    return {
        "companies_compared": len(comparison_results),
        "business_comparison": comparison_results,
    }
