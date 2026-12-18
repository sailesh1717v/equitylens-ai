import pandas as pd
import pytest
from analysis.balance_sheet_analyzer import calculate_balance_sheet_ratios

@pytest.fixture
def balance_data():
    return pd.DataFrame([
        {"metric": "total_debt", "reporting_period": "2025-03-31", "value": 200},
        {"metric": "shareholders_equity", "reporting_period": "2025-03-31", "value": 400},
        {"metric": "current_assets", "reporting_period": "2025-03-31", "value": 300},
        {"metric": "current_liabilities", "reporting_period": "2025-03-31", "value": 150},
        {"metric": "inventory", "reporting_period": "2025-03-31", "value": 50},
    ])

def test_calculates_debt_to_equity(balance_data):
    result = calculate_balance_sheet_ratios(balance_data)
    assert result.loc[0, "debt_to_equity"] == pytest.approx(0.5)

def test_calculates_current_ratio(balance_data):
    result = calculate_balance_sheet_ratios(balance_data)
    assert result.loc[0, "current_ratio"] == pytest.approx(2.0)

def test_calculates_quick_ratio(balance_data):
    result = calculate_balance_sheet_ratios(balance_data)
    assert result.loc[0, "quick_ratio"] == pytest.approx(1.6666667)

def test_missing_metrics_return_none():
    data = pd.DataFrame([
        {"metric": "total_debt", "reporting_period": "2025-03-31", "value": 100}
    ])
    result = calculate_balance_sheet_ratios(data)

    assert pd.isna(result.loc[0, "debt_to_equity"])
    assert pd.isna(result.loc[0, "current_ratio"])
    assert pd.isna(result.loc[0, "quick_ratio"])

def test_zero_equity_avoids_division_by_zero(balance_data):
    balance_data.loc[
        balance_data["metric"] == "shareholders_equity", "value"
    ] = 0

    result = calculate_balance_sheet_ratios(balance_data)

    assert pd.isna(result.loc[0, "debt_to_equity"])

def test_zero_current_liabilities_avoids_division_by_zero(balance_data):
    balance_data.loc[
        balance_data["metric"] == "current_liabilities", "value"
    ] = 0

    result = calculate_balance_sheet_ratios(balance_data)

    assert pd.isna(result.loc[0, "current_ratio"])
    assert pd.isna(result.loc[0, "quick_ratio"])

def test_invalid_input_type():
    with pytest.raises(TypeError):
        calculate_balance_sheet_ratios([])

def test_missing_columns():
    data = pd.DataFrame({"metric": ["total_debt"]})

    with pytest.raises(ValueError):
        calculate_balance_sheet_ratios(data)
