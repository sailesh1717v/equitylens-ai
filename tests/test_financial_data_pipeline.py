import pandas as pd
import pytest
from analysis.financial_data_pipeline import process_financial_data

@pytest.fixture
def sample_financial_data():
    statement = pd.DataFrame({
        "metric": ["revenue", "net_income"],
        "original_metric": ["Total Revenue", "Net Income"],
        "reporting_period": [
            pd.Timestamp("2025-03-31"),
            pd.Timestamp("2025-03-31")
        ],
        "value": [50000000, 10000000],
        "currency": ["INR", "INR"],
        "unit": ["currency_units", "currency_units"],
        "statement_type": ["income", "income"],
        "frequency": ["annual", "annual"],
        "source": ["Yahoo Finance", "Yahoo Finance"]
    })

    return {
        "symbol": "TEST.NS",
        "profile": {"currency": "INR"},
        "historical_data": pd.DataFrame(),
        "financial_statements": {
            "income": statement
        }
    }

def test_pipeline_processes_valid_data(sample_financial_data):
    result = process_financial_data(sample_financial_data)

    assert "income" in result["financial_statements"]
    assert result["validation_reports"]["income"]["is_valid"] is True

def test_pipeline_converts_inr_to_crore(sample_financial_data):
    result = process_financial_data(sample_financial_data)

    income = result["financial_statements"]["income"]

    assert income["display_value"].tolist() == [5.0, 1.0]

def test_pipeline_preserves_original_values(sample_financial_data):
    result = process_financial_data(sample_financial_data)

    income = result["financial_statements"]["income"]

    assert income["value"].tolist() == [50000000, 10000000]

def test_pipeline_rejects_invalid_statement_type(sample_financial_data):
    sample_financial_data["financial_statements"] = {
        "invalid": pd.DataFrame()
    }

    with pytest.raises(ValueError, match="Invalid statement type"):
        process_financial_data(sample_financial_data)

def test_pipeline_rejects_missing_statements():
    with pytest.raises(ValueError, match="Financial statements are missing"):
        process_financial_data({"symbol": "TEST.NS"})

def test_pipeline_rejects_non_dictionary_input():
    with pytest.raises(TypeError):
        process_financial_data("invalid data")

def test_pipeline_includes_growth_analysis(sample_financial_data):
    result = process_financial_data(sample_financial_data)

    assert "growth_analysis" in result
    assert result["growth_analysis"] is not None

    growth = result["growth_analysis"]

    assert set(growth["metric"]) == {"revenue", "net_income"}

def test_pipeline_growth_analysis_uses_original_values(sample_financial_data):
    result = process_financial_data(sample_financial_data)

    growth = result["growth_analysis"]

    assert growth["value"].tolist() == [10000000,50000000]

