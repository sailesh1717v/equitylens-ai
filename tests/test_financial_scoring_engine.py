import pandas as pd
import pytest

from analysis.financial_scoring_engine import calculate_financial_score

def create_analysis_data():
    return {
        "growth_analysis": pd.DataFrame([
            {
                "metric": "revenue",
                "reporting_period": "FY2025",
                "frequency": "annual",
                "yoy_growth_pct": 25,
                "qoq_growth_pct": None,
            },
            {
                "metric": "net_income",
                "reporting_period": "FY2025",
                "frequency": "annual",
                "yoy_growth_pct": 20,
                "qoq_growth_pct": None,
            },
        ]),
        "profitability_analysis": pd.DataFrame([
            {
                "reporting_period": "FY2025",
                "operating_profit_margin_pct": 25,
                "net_profit_margin_pct": 20,
            },
        ]),
        "financial_health_analysis": pd.DataFrame([
            {
                "reporting_period": "FY2025",
                "roe_pct": 25,
                "roce_pct": 25,
                "debt_to_equity": 0.2,
                "current_ratio": 2.5,
                "quick_ratio": 1.5,
            },
        ]),
        "balance_sheet_analysis": pd.DataFrame([
            {
                "reporting_period": "FY2025",
                "debt_to_equity": 0.2,
                "current_ratio": 2.5,
                "quick_ratio": 1.5,
            },
        ]),
        "cash_flow_analysis": pd.DataFrame([
            {
                "reporting_period": "FY2025",
                "operating_cash_flow": 1500,
                "capital_expenditure": 300,
                "free_cash_flow": 1200,
                "net_income": 1000,
                "cash_conversion_ratio": 1.5,
                "cash_flow_assessment": "Operating Cash Flow Meets or Exceeds Net Income",
            },
        ]),
    }

def test_all_categories_score_100():
    result = calculate_financial_score(create_analysis_data())

    assert result["overall_score"] == 100
    assert result["data_coverage_pct"] == 100

def test_category_scores_are_returned():
    result = calculate_financial_score(create_analysis_data())

    assert set(result["category_scores"].keys()) == {
        "growth",
        "profitability",
        "returns",
        "leverage",
        "liquidity",
        "cash_flow",
    }

def test_missing_category_is_excluded_and_coverage_reduced():
    data = create_analysis_data()
    data["growth_analysis"] = None
    data["profitability_analysis"] = None
    data["financial_health_analysis"] = None
    data["balance_sheet_analysis"] = None

    result = calculate_financial_score(data)

    assert result["data_coverage_pct"] == 18.18
    assert result["available_metrics"] == 2
    assert result["total_metrics"] == 11
    assert result["category_scores"]["growth"] is None

def test_negative_growth_scores_zero():
    data = create_analysis_data()
    data["growth_analysis"].loc[
        data["growth_analysis"]["metric"] == "revenue",
        "yoy_growth_pct",
    ] = -20

    result = calculate_financial_score(data)

    assert result["category_scores"]["growth"] < 100

def test_high_debt_scores_poorly():
    data = create_analysis_data()
    data["balance_sheet_analysis"].loc[0, "debt_to_equity"] = 3

    result = calculate_financial_score(data)

    assert result["category_scores"]["leverage"] == 0

def test_negative_free_cash_flow_scores_poorly():
    data = create_analysis_data()
    data["cash_flow_analysis"].loc[0, "free_cash_flow"] = -500

    result = calculate_financial_score(data)

    assert result["category_scores"]["cash_flow"] < 100

def test_strengths_and_weaknesses_are_returned():
    result = calculate_financial_score(create_analysis_data())

    assert isinstance(result["strengths"], list)
    assert isinstance(result["weaknesses"], list)

def test_invalid_input_raises_type_error():
    with pytest.raises(TypeError):
        calculate_financial_score("invalid data")

def test_no_available_data_raises_error():
    data = {
        "growth_analysis": None,
        "profitability_analysis": None,
        "financial_health_analysis": None,
        "balance_sheet_analysis": None,
        "cash_flow_analysis": None,
    }

    with pytest.raises(ValueError):
        calculate_financial_score(data)

def test_metric_level_coverage_is_not_category_level_coverage():
    data = create_analysis_data()

    data["growth_analysis"] = pd.DataFrame([
        {
            "metric": "revenue",
            "reporting_period": "FY2025",
            "frequency": "annual",
            "yoy_growth_pct": 25,
            "qoq_growth_pct": None,
        },
    ])

    result = calculate_financial_score(data)

    assert result["available_metrics"] == 10
    assert result["total_metrics"] == 11
    assert result["data_coverage_pct"] == 90.91
