import pandas as pd
import pytest

from analysis.cash_flow_analyzer import calculate_cash_flow_analysis

def create_cashflow():
    return pd.DataFrame([
        {
            "metric": "operating_cash_flow",
            "reporting_period": "FY2025",
            "value": 1500,
        },
        {
            "metric": "capital_expenditure",
            "reporting_period": "FY2025",
            "value": -300,
        },
    ])

def create_income():
    return pd.DataFrame([
        {
            "metric": "net_income",
            "reporting_period": "FY2025",
            "value": 1000,
        },
    ])

def test_free_cash_flow_calculation():
    result = calculate_cash_flow_analysis(
        create_cashflow(), create_income()
    )

    assert result.iloc[0]["free_cash_flow"] == 1200

def test_negative_capex_is_handled():
    cashflow = create_cashflow()

    result = calculate_cash_flow_analysis(
        cashflow, create_income()
    )

    assert result.iloc[0]["capital_expenditure"] == 300

def test_cash_conversion_ratio():
    result = calculate_cash_flow_analysis(
        create_cashflow(), create_income()
    )

    assert result.iloc[0]["cash_conversion_ratio"] == 1.5

def test_cash_flow_meets_net_income():
    result = calculate_cash_flow_analysis(
        create_cashflow(), create_income()
    )

    assert result.iloc[0]["cash_flow_assessment"] == (
        "Operating Cash Flow Meets or Exceeds Net Income"
    )

def test_cash_flow_below_net_income():
    cashflow = create_cashflow()
    cashflow.loc[0, "value"] = 500

    result = calculate_cash_flow_analysis(
        cashflow, create_income()
    )

    assert result.iloc[0]["cash_flow_assessment"] == (
        "Operating Cash Flow Below Net Income"
    )

def test_negative_operating_cash_flow_is_valid():
    cashflow = create_cashflow()
    cashflow.loc[0, "value"] = -200

    result = calculate_cash_flow_analysis(
        cashflow, create_income()
    )

    assert result.iloc[0]["operating_cash_flow"] == -200
    assert result.iloc[0]["free_cash_flow"] == -500

def test_missing_capex_returns_nan_fcf():
    cashflow = create_cashflow()
    cashflow = cashflow[
        cashflow["metric"] != "capital_expenditure"
    ]

    result = calculate_cash_flow_analysis(
        cashflow, create_income()
    )

    assert pd.isna(result.iloc[0]["free_cash_flow"])

def test_missing_net_income_returns_insufficient_data():
    income = pd.DataFrame([
        {
            "metric": "revenue",
            "reporting_period": "FY2025",
            "value": 5000,
        },
    ])
    result = calculate_cash_flow_analysis(
        create_cashflow(), income
    )

    assert result.iloc[0]["cash_flow_assessment"] == "Insufficient Data"
    assert pd.isna(result.iloc[0]["net_income"])


def test_empty_cashflow_raises_error():
    with pytest.raises(ValueError):
        calculate_cash_flow_analysis(
            pd.DataFrame(columns=["metric", "reporting_period", "value"]),
            create_income(),
        )

def test_missing_required_column_raises_error():
    cashflow = pd.DataFrame([
        {"metric": "operating_cash_flow", "value": 100}
    ])

    with pytest.raises(ValueError):
        calculate_cash_flow_analysis(
            cashflow, create_income()
        )
