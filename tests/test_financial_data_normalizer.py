import pandas as pd
import pytest
from market_data.financial_data_normalizer import normalize_financial_statement

def test_normalize_known_metrics():
    statement = pd.DataFrame({
        pd.Timestamp("2025-03-31"): [1000, 200],
        pd.Timestamp("2024-03-31"): [800, 150]
    }, index=["Total Revenue", "Net Income"])

    result = normalize_financial_statement(statement)

    assert len(result) == 4
    assert "revenue" in result["metric"].values
    assert "net_income" in result["metric"].values

def test_preserve_original_metric_names():
    statement = pd.DataFrame(
        {"2025": [500]},
        index=["Operating Income"]
    )

    result = normalize_financial_statement(statement)

    assert result.iloc[0]["original_metric"] == "Operating Income"
    assert result.iloc[0]["metric"] == "operating_income"

def test_preserve_missing_values():
    statement = pd.DataFrame(
        {"2025": [float("nan")]},
        index=["Net Income"]
    )

    result = normalize_financial_statement(statement)

    assert pd.isna(result.iloc[0]["value"])

def test_empty_statement():
    with pytest.raises(ValueError, match="cannot be empty"):
        normalize_financial_statement(pd.DataFrame())

def test_invalid_input_type():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        normalize_financial_statement("invalid data")

def test_unknown_metrics():
    statement = pd.DataFrame(
        {"2025": [100]},
        index=["Unknown Financial Metric"]
    )

    with pytest.raises(ValueError, match="No recognized"):
        normalize_financial_statement(statement)

def test_normalize_income_statement_metrics():
    statement = pd.DataFrame(
        {"2025": [1000, 200, 150]},
        index=[
            "Operating Revenue",
            "Operating Income",
            "Net Income"
        ]
    )

    result = normalize_financial_statement(statement)

    assert set(result["metric"]) == {
        "revenue",
        "operating_income",
        "net_income"
    }

def test_normalize_balance_sheet_metrics():
    statement = pd.DataFrame(
        {"2025": [5000, 3000, 2000]},
        index=[
            "Total Assets",
            "Total Liabilities Net Minority Interest",
            "Stockholders Equity"
        ]
    )

    result = normalize_financial_statement(statement)

    assert set(result["metric"]) == {
        "total_assets",
        "total_liabilities",
        "shareholders_equity"
    }

def test_normalize_cashflow_metrics():
    statement = pd.DataFrame(
        {"2025": [500, -100, 400]},
        index=[
            "Operating Cash Flow",
            "Capital Expenditure",
            "Free Cash Flow"
        ]
    )

    result = normalize_financial_statement(statement)

    assert set(result["metric"]) == {
        "operating_cash_flow",
        "capital_expenditure",
        "free_cash_flow"
    }
