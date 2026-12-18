import pandas as pd
import pytest
from analysis.profitability_analyzer import (
    calculate_profitability_ratios,
)

@pytest.fixture
def sample_income_statement():
    return pd.DataFrame([
        {
            "metric": "revenue",
            "reporting_period": "2025-03-31",
            "value": 1000,
        },
        {
            "metric": "gross_profit",
            "reporting_period": "2025-03-31",
            "value": 600,
        },
        {
            "metric": "operating_income",
            "reporting_period": "2025-03-31",
            "value": 200,
        },
        {
            "metric": "net_income",
            "reporting_period": "2025-03-31",
            "value": 100,
        },
    ])

def test_calculates_profitability_ratios(sample_income_statement):
    result = calculate_profitability_ratios(sample_income_statement)

    row = result.iloc[0]

    assert row["gross_profit_margin_pct"] == 60
    assert row["operating_profit_margin_pct"] == 20
    assert row["net_profit_margin_pct"] == 10

def test_returns_reporting_period(sample_income_statement):
    result = calculate_profitability_ratios(sample_income_statement)

    assert len(result) == 1
    assert str(result.iloc[0]["reporting_period"]) == "2025-03-31"

def test_missing_metric_returns_nan(sample_income_statement):
    data = sample_income_statement[
        sample_income_statement["metric"] != "gross_profit"
    ]

    result = calculate_profitability_ratios(data)

    assert pd.isna(result.iloc[0]["gross_profit_margin_pct"])

def test_zero_revenue_returns_nan(sample_income_statement):
    data = sample_income_statement.copy()

    data.loc[data["metric"] == "revenue", "value"] = 0

    result = calculate_profitability_ratios(data)

    assert pd.isna(result.iloc[0]["net_profit_margin_pct"])

def test_empty_dataframe_raises_error():
    with pytest.raises(ValueError):
        calculate_profitability_ratios(pd.DataFrame())

def test_invalid_input_raises_error():
    with pytest.raises(TypeError):
        calculate_profitability_ratios("invalid")

def test_missing_columns_raises_error():
    data = pd.DataFrame({"metric": ["revenue"]})

    with pytest.raises(ValueError):
        calculate_profitability_ratios(data)
