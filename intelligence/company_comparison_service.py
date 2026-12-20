from market_data.financial_data_service import fetch_company_financial_data
from analysis.financial_data_pipeline import process_financial_data
from intelligence.company_profile import build_company_profile
from intelligence.business_research_service import research_company_business
from intelligence.competitor_data_model import build_competitor_profile
from intelligence.competitor_identification import identify_competitors
from analysis.financial_comparison_engine import compare_companies
from intelligence.business_comparison_engine import compare_businesses
from intelligence.competitive_intelligence_report import generate_competitive_intelligence_report

def extract_latest_growth_metrics(growth_analysis):
    """Extract latest available annual growth metrics."""

    revenue_growth = None
    profit_growth = None

    if growth_analysis is None:
        return revenue_growth, profit_growth
    if hasattr(growth_analysis, "to_dict"):
        growth_analysis = growth_analysis.to_dict(orient="records")
    if not isinstance(growth_analysis, list):
        return revenue_growth, profit_growth

    for metric, output_key in [
        ("revenue", "revenue_growth"),
        ("net_income", "profit_growth"),
    ]:
        records = [
            row for row in growth_analysis
            if isinstance(row, dict)
            and row.get("metric") == metric
            and row.get("yoy_growth_pct") is not None
        ]

        if records:
            records.sort(
                key=lambda row: str(row.get("reporting_period", ""))
            )

            latest = records[-1]
            value = latest.get("yoy_growth_pct")

            if output_key == "revenue_growth":
                revenue_growth = value
            else:
                profit_growth = value

    return revenue_growth, profit_growth


def convert_analysis_to_records(analysis):
    """Convert Pandas analysis output into report-friendly data."""

    if analysis is None:
        return []
    if hasattr(analysis, "to_dict"):
        try:
            return analysis.to_dict(orient="records")
        except TypeError:
            return analysis.to_dict()
    if isinstance(analysis, dict):
        return analysis
    if isinstance(analysis, list):
        return analysis

    return analysis

def extract_latest_profitability_metrics(profitability_analysis):
    """Extract latest available profitability ratios."""

    if profitability_analysis is None:
        return {}
    if hasattr(profitability_analysis, "to_dict"):
        profitability_analysis = profitability_analysis.to_dict(
            orient="records"
        )
    if not isinstance(profitability_analysis, list):
        return {}

    records = [
        row for row in profitability_analysis
        if isinstance(row, dict)
    ]
    if not records:
        return {}

    records.sort(
        key=lambda row: str(row.get("reporting_period", ""))
    )
    latest = records[-1]

    return {
        "gross_profit_margin_pct": latest.get(
            "gross_profit_margin_pct"
        ),
        "operating_profit_margin_pct": latest.get(
            "operating_profit_margin_pct"
        ),
        "net_profit_margin_pct": latest.get(
            "net_profit_margin_pct"
        ),
    }

def research_comparison_company(symbol, frequency="annual"):
    """
    Fetch and process financial data and indexed business documents
    for one company, then construct a competitor profile.
    """

    data = fetch_company_financial_data(
        symbol,
        frequency=frequency,
        historical_period="1y",
    )

    data = process_financial_data(data)

    company_profile = build_company_profile(data, data)
    company_info = company_profile["company_information"]
    company_name = company_info.get("name") or symbol

    business_result = research_company_business(
        company=company_name,
        financial_year=None,
        top_k=5,
    )

    business_data = {}

    if business_result.get("status") == "success":
        business_data = business_result.get(
            "business_intelligence", {}
        )
    profitability_analysis = data.get("profitability_analysis")

    profitability_metrics = extract_latest_profitability_metrics(
        profitability_analysis
    )
    financial_score = data.get("financial_score")
    growth_analysis = data.get("growth_analysis")
    revenue_growth, profit_growth = extract_latest_growth_metrics(
        growth_analysis
    )
    financial_performance = {
        "financial_score": (
            financial_score.get("overall_score")
            if financial_score else None
        ),
        "data_coverage_pct": (
            financial_score.get("data_coverage_pct")
            if financial_score else None
        ),
        "category_scores": (
            financial_score.get("category_scores", {})
            if financial_score else {}
        ),
        "strengths": (
            financial_score.get("strengths", [])
            if financial_score else []
        ),
        "weaknesses": (
            financial_score.get("weaknesses", [])
            if financial_score else []
        ),
        "growth_analysis": convert_analysis_to_records(
            data.get("growth_analysis")
        ),
        "profitability_analysis": convert_analysis_to_records(
            data.get("profitability_analysis")
        ),
        "financial_health_analysis": convert_analysis_to_records(
            data.get("financial_health_analysis")
        ),
        "balance_sheet_analysis": convert_analysis_to_records(
            data.get("balance_sheet_analysis")
        ),
        "cash_flow_analysis": convert_analysis_to_records(
            data.get("cash_flow_analysis")
        ),
        "revenue_growth": revenue_growth,
        "profit_growth": profit_growth,

        "profitability": profitability_metrics.get(
            "net_profit_margin_pct"
        ),
        "gross_profit_margin_pct": profitability_metrics.get(
            "gross_profit_margin_pct"
        ),
        "operating_profit_margin_pct": profitability_metrics.get(
            "operating_profit_margin_pct"
        ),
        "net_profit_margin_pct": profitability_metrics.get(
            "net_profit_margin_pct"
        ),
    }

    financial_analysis = {
        "company_information": company_info,
        "financial_performance": financial_performance,
        "revenue_growth": revenue_growth,
        "profit_growth": profit_growth,
    }

    return build_competitor_profile(
        company_name=company_name,
        financial_analysis=financial_analysis,
        business_intelligence=business_data,
    )

def compare_company_group(target_symbol, competitor_symbols, frequency="annual"):
    """
    Research a target company and its competitors, then generate
    a combined competitive intelligence report.
    """

    target_profile = research_comparison_company(
        target_symbol,
        frequency,
    )

    competitor_profiles = []

    for symbol in competitor_symbols:
        profile = research_comparison_company(
            symbol,
            frequency,
        )
        competitor_profiles.append(profile)

    company_universe = [target_profile] + competitor_profiles

    identified_competitors = identify_competitors(
        target_profile,
        company_universe,
        max_competitors=len(competitor_profiles),
    )

    selected_profiles = [
        item["company_profile"]
        for item in identified_competitors
    ]

    all_profiles = [target_profile] + selected_profiles
    financial_comparison = compare_companies(all_profiles)
    business_comparison = compare_businesses(all_profiles)

    report = generate_competitive_intelligence_report(
        target_company=target_profile,
        competitor_profiles=selected_profiles,
        financial_comparison=financial_comparison,
        business_comparison=business_comparison,
    )

    return report
