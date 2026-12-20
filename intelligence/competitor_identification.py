def identify_competitors(target_company, company_universe, max_competitors=5):
    """
    Identify potential competitors using sector and industry similarity.

    Args:
        target_company: Dictionary containing target company information.
        company_universe: List of company profile dictionaries.
        max_competitors: Maximum number of competitors to return.

    Returns:
        List of potential competitor profiles ranked by relevance.
    """

    if not isinstance(target_company, dict):
        raise TypeError("target_company must be a dictionary.")
    if not isinstance(company_universe, list):
        raise TypeError("company_universe must be a list.")
    if not isinstance(max_competitors, int) or max_competitors <= 0:
        raise ValueError("max_competitors must be a positive integer.")

    target_info = target_company.get("company_information", {})
    target_name = target_info.get("name", "").strip().lower()
    target_sector = target_info.get("sector")
    target_industry = target_info.get("industry")

    competitors = []

    for company in company_universe:
        if not isinstance(company, dict):
            continue

        company_info = company.get("company_information", {})
        company_name = company_info.get("name", "").strip().lower()
        company_sector = company_info.get("sector")
        company_industry = company_info.get("industry")

        if company_name == target_name:
            continue

        score = 0
        reasons = []

        if target_industry and company_industry:
            if target_industry.lower() == company_industry.lower():
                score += 2
                reasons.append("Same industry")
        if target_sector and company_sector:
            if target_sector.lower() == company_sector.lower():
                score += 1
                reasons.append("Same sector")

        if score > 0:
            competitors.append({
                "company_name": company_info.get("name"),
                "symbol": company_info.get("symbol"),
                "sector": company_sector,
                "industry": company_industry,
                "similarity_score": score,
                "match_reasons": reasons,
                "company_profile": company,
            })

    competitors.sort(
        key=lambda company: company["similarity_score"],
        reverse=True,
    )

    return competitors[:max_competitors]
