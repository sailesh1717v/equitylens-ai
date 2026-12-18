import pandas as pd
import pytest
from analysis.financial_health_analyzer import calculate_financial_health_ratios

@pytest.fixture
def sample_statements():
    period = pd.Timestamp("2025-03-31")

    income = pd.DataFrame([
        {
            "metric": "net_income",
            "reporting_period": period,
            "value": 200,
        },
        {
            "metric": "operating_income",
            "reporting_period": period,
            "value": 300,
        },
    ])

    balance = pd.DataFrame([
        {"metric": "shareholders_equity", "reporting_period": period, "value": 1000},
        {"metric": "total_debt", "reporting_period": period, "value": 500},
        {"metric": "total_assets", "reporting_period": period, "value": 2000},
        {"metric": "current_assets", "reporting_period": period, "value": 800},
        {"metric": "current_liabilities", "reporting_period": period, "value": 400},
        {"metric": "inventory", "reporting_period": period, "value": 100},
        {"metric": "total_liabilities", "reporting_period": period, "value": 1000},
    ])

    return income, balance


def test_calculates_roe(sample_statements):
    income, balance = sample_statements

    result = calculate_financial_health_ratios(income, balance)

    assert result.iloc[0]["roe_pct"] == pytest.approx(20.0)

def test_calculates_roce(sample_statements):
    income, balance = sample_statements

    result = calculate_financial_health_ratios(income, balance)

    assert result.iloc[0]["roce_pct"] == pytest.approx(18.75)

def test_calculates_debt_to_equity(sample_statements):
    income, balance = sample_statements

    result = calculate_financial_health_ratios(income, balance)

    assert result.iloc[0]["debt_to_equity"] == pytest.approx(0.5)

def test_calculates_current_ratio(sample_statements):
    income, balance = sample_statements

    result = calculate_financial_health_ratios(income, balance)

    assert result.iloc[0]["current_ratio"] == pytest.approx(2.0)

def test_calculates_quick_ratio(sample_statements):
    income, balance = sample_statements

    result = calculate_financial_health_ratios(income, balance)

    assert result.iloc[0]["quick_ratio"] == pytest.approx(1.75)

def test_missing_metric_returns_none(sample_statements):
    income, balance = sample_statements

    balance = balance[
        balance["metric"] != "shareholders_equity"
    ]

    result = calculate_financial_health_ratios(income, balance)

    assert result.iloc[0]["roe_pct"] is None
    assert result.iloc[0]["debt_to_equity"] is None

def test_empty_balance_statement():
    income = pd.DataFrame(
        columns=["metric", "reporting_period", "value"]
    )
    balance = pd.DataFrame(
        columns=["metric", "reporting_period", "value"]
    )
    result = calculate_financial_health_ratios(income, balance)

    assert result.empty