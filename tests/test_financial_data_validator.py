import pandas as pd
import pytest
from analysis.financial_data_validator import validate_financial_data

@pytest.fixture
def valid_financial_data():
    return pd.DataFrame({
        "metric": ["revenue", "net_income"],
        "original_metric": ["Total Revenue", "Net Income"],
        "reporting_period": pd.to_datetime([
            "2025-03-31", "2025-03-31"
        ]),
        "value": [1000.0, 200.0],
        "currency": ["INR", "INR"],
        "unit": ["currency_units", "currency_units"],
        "statement_type": ["income", "income"],
        "frequency": ["annual", "annual"],
        "source": ["Yahoo Finance", "Yahoo Finance"],
    })

def test_valid_financial_data(valid_financial_data):
    result = validate_financial_data(valid_financial_data)

    assert result["is_valid"] is True
    assert result["total_records"] == 2
    assert result["errors"] == []

def test_empty_dataframe():
    with pytest.raises(ValueError, match="cannot be empty"):
        validate_financial_data(pd.DataFrame())

def test_missing_required_columns(valid_financial_data):
    data = valid_financial_data.drop(columns=["currency"])

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_financial_data(data)

def test_missing_metric(valid_financial_data):
    data = valid_financial_data.copy()
    data.loc[0, "metric"] = None

    result = validate_financial_data(data)

    assert result["is_valid"] is False
    assert "Metric contains missing values." in result["errors"]

def test_missing_financial_values(valid_financial_data):
    data = valid_financial_data.copy()
    data.loc[0, "value"] = None

    result = validate_financial_data(data)

    assert result["is_valid"] is True
    assert any("financial values are missing" in warning for warning in result["warnings"])

def test_invalid_statement_type(valid_financial_data):
    data = valid_financial_data.copy()
    data.loc[0, "statement_type"] = "unknown"

    result = validate_financial_data(data)

    assert result["is_valid"] is False
    assert any("Invalid statement types" in error for error in result["errors"])

def test_invalid_frequency(valid_financial_data):
    data = valid_financial_data.copy()
    data.loc[0, "frequency"] = "monthly"

    result = validate_financial_data(data)

    assert result["is_valid"] is False
    assert any("Invalid reporting frequencies" in error for error in result["errors"])

def test_duplicate_records(valid_financial_data):
    duplicate = pd.concat(
        [valid_financial_data, valid_financial_data.iloc[[0]]],
        ignore_index=True
    )

    result = validate_financial_data(duplicate)

    assert result["is_valid"] is True
    assert any("duplicate records" in warning for warning in result["warnings"])

def test_non_dataframe_input():
    with pytest.raises(TypeError, match="pandas DataFrame"):
        validate_financial_data([1, 2, 3])

def test_infinite_financial_value(valid_financial_data):
    data = valid_financial_data.copy()
    data.loc[0, "value"] = float("inf")

    result = validate_financial_data(data)

    assert result["is_valid"] is False
    assert "Financial values cannot be infinite." in result["errors"]


def test_empty_metric_name(valid_financial_data):
    data = valid_financial_data.copy()
    data.loc[0, "metric"] = " "

    result = validate_financial_data(data)

    assert result["is_valid"] is False
    assert "Metric contains empty names." in result["errors"]

def test_empty_currency(valid_financial_data):
    data = valid_financial_data.copy()
    data.loc[0, "currency"] = ""

    result = validate_financial_data(data)

    assert any("empty currency" in warning for warning in result["warnings"])

def test_empty_unit(valid_financial_data):
    data = valid_financial_data.copy()
    data.loc[0, "unit"] = ""

    result = validate_financial_data(data)

    assert any("empty unit" in warning for warning in result["warnings"])
    
def test_invalid_reporting_date(valid_financial_data):
    data = valid_financial_data.copy()
    data["reporting_period"] = data["reporting_period"].astype(object)
    data.loc[0, "reporting_period"] = "not-a-date"

    result = validate_financial_data(data)

    assert result["is_valid"] is False
    assert "Reporting periods contain invalid dates." in result["errors"]