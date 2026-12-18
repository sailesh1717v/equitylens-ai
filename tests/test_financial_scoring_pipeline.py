import pandas as pd
import pytest

from analysis.financial_data_pipeline import process_financial_data

def create_statement(metrics, statement_type):
    return pd.DataFrame([
        {
            "metric": metric,
            "original_metric": metric,
            "reporting_period": "2025-12-31",
            "value": float(value),
            "currency": "INR",
            "unit": "crore",
            "statement_type": statement_type,
            "frequency": "annual",
            "source": "test",
        }
        for metric, value in metrics.items()
    ])

def create_financial_data():
    return {
        "financial_statements": {
            "income": create_statement({
                "revenue": 1000,
                "gross_profit": 500,
                "operating_income": 250,
                "net_income": 200,
            }, "income"),

            "balance": create_statement({
                "total_debt": 100,
                "shareholders_equity": 500,
                "total_assets": 1000,
                "current_assets": 300,
                "current_liabilities": 150,
                "inventory": 50,
            }, "balance"),

            "cashflow": create_statement({
                "operating_cash_flow": 250,
                "capital_expenditure": -50,
            }, "cashflow"),
        }
    }

def test_pipeline_returns_financial_score():
    result = process_financial_data(create_financial_data())

    assert "financial_score" in result
    assert result["financial_score"] is not None

def test_pipeline_score_contains_all_categories():
    result = process_financial_data(create_financial_data())

    score = result["financial_score"]

    assert set(score["category_scores"].keys()) == {
        "growth",
        "profitability",
        "returns",
        "leverage",
        "liquidity",
        "cash_flow",
    }

def test_pipeline_score_is_between_zero_and_100():
    result = process_financial_data(create_financial_data())

    score = result["financial_score"]["overall_score"]

    assert 0 <= score <= 100

def test_pipeline_score_contains_data_coverage():
    result = process_financial_data(create_financial_data())

    assert "data_coverage_pct" in result["financial_score"]

def test_pipeline_handles_missing_cashflow_statement():
    data = create_financial_data()
    del data["financial_statements"]["cashflow"]

    result = process_financial_data(data)

    assert result["financial_score"] is not None
    assert result["financial_score"]["category_scores"]["cash_flow"] is None

def test_pipeline_handles_missing_balance_statement():
    data = create_financial_data()
    del data["financial_statements"]["balance"]

    result = process_financial_data(data)

    assert result["financial_score"] is not None
    assert result["financial_score"]["category_scores"]["returns"] is None
