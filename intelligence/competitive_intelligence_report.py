from datetime import datetime

def _format_value(value, suffix=""):
    """Format available values and handle missing data safely."""
    if value is None:
        return "N/A"
    if isinstance(value, (int, float)):
        return f"{value:.2f}{suffix}"

    return str(value)

def _format_company_row(company):
    """Create a readable financial comparison row."""

    return (
        f"{company.get('company_name') or 'Unknown'} "
        f"({company.get('symbol') or 'N/A'}) | "
        f"Revenue Growth: {_format_value(company.get('revenue_growth'), '%')} | "
        f"Profit Growth: {_format_value(company.get('profit_growth'), '%')} | "
        f"Net Margin: {_format_value(company.get('net_profit_margin_pct', company.get('profitability')), '%')} | "
        f"Financial Score: {_format_value(company.get('financial_score'), '/100')}"
    )

def generate_competitive_intelligence_report(
    target_company,
    competitor_profiles,
    financial_comparison,
    business_comparison,
):
    """
    Combine financial and business comparisons into a readable
    competitive intelligence report while preserving structured data.
    """

    if not isinstance(target_company, dict):
        raise TypeError("target_company must be a dictionary.")

    if not isinstance(competitor_profiles, list):
        raise TypeError("competitor_profiles must be a list.")

    if not isinstance(financial_comparison, dict):
        raise TypeError("financial_comparison must be a dictionary.")

    if not isinstance(business_comparison, dict):
        raise TypeError("business_comparison must be a dictionary.")

    target_info = target_company.get("company_information", {})
    target_name = target_info.get("name") or "Unknown Company"
    target_symbol = target_info.get("symbol") or "N/A"

    financial_results = financial_comparison.get(
        "comparison_results", []
    )

    business_results = business_comparison.get(
        "business_comparison", []
    )

    competitor_details = []

    for profile in competitor_profiles:
        company_info = profile.get("company_information", {})

        competitor_details.append({
            "name": company_info.get("name") or "Unknown Company",
            "symbol": company_info.get("symbol") or "N/A",
            "sector": company_info.get("sector"),
            "industry": company_info.get("industry"),
        })

    report_lines = [
        "=" * 60,
        "EQUITYLENS AI - COMPETITIVE INTELLIGENCE REPORT",
        "=" * 60,
        "",
        f"Target Company: {target_name} ({target_symbol})",
        f"Sector: {target_info.get('sector') or 'N/A'}",
        f"Industry: {target_info.get('industry') or 'N/A'}",
        "",
        "COMPETITORS",
        "-" * 60,
    ]

    if competitor_details:
        for competitor in competitor_details:
            report_lines.append(
                f"- {competitor['name']} ({competitor['symbol']})"
            )
    else:
        report_lines.append("No competitors available.")

    report_lines.extend([
        "",
        "FINANCIAL COMPARISON",
        "-" * 60,
    ])

    if financial_results:
        for company in financial_results:
            report_lines.append(_format_company_row(company))
    else:
        report_lines.append("Financial comparison data unavailable.")

    report_lines.extend([
        "",
        "BUSINESS COMPARISON",
        "-" * 60,
    ])

    if business_results:
        for company in business_results:
            name = company.get("company_name") or "Unknown Company"
            symbol = company.get("symbol") or "N/A"

            report_lines.append(f"\n{name} ({symbol})")

            for field, label in [
                ("business_overview", "Overview"),
                ("products_services", "Products & Services"),
                ("business_segments", "Business Segments"),
                ("competitive_advantages", "Competitive Advantages"),
                ("business_risks", "Business Risks"),
                ("revenue_sources", "Revenue Sources"),
            ]:
                value = company.get(field)

                if value:
                    report_lines.append(f"{label}: {value}")
                else:
                    report_lines.append(f"{label}: N/A")
    else:
        report_lines.append("Business comparison data unavailable.")

    report_lines.extend([
        "",
        "DISCLAIMER",
        "-" * 60,
        (
            "This report provides comparative financial and business "
            "information for research purposes. It is not a guaranteed "
            "investment outcome or a personalized buy/sell recommendation."
        ),
        "",
        f"Generated At: {datetime.now().isoformat()}",
        "=" * 60,
    ])

    formatted_report = "\n".join(report_lines)

    return {
        "report_title": "Competitive Intelligence Report",

        "target_company": {
            "name": target_name,
            "symbol": target_info.get("symbol"),
            "sector": target_info.get("sector"),
            "industry": target_info.get("industry"),
        },

        "competitors": competitor_details,

        "financial_comparison": financial_results,

        "business_comparison": business_results,

        "formatted_report": formatted_report,

        "report_metadata": {
            "generated_at": datetime.now().isoformat(),
            "companies_compared": len(competitor_profiles),
            "report_type": "competitive_intelligence",
        },

        "disclaimer": (
            "This report provides comparative financial and business "
            "information for research purposes. It is not a guaranteed "
            "investment outcome or a personalized buy/sell recommendation."
        ),
    }
