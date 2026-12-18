import pandas as pd
import pytest
from analysis.growth_analyzer import calculate_growth

@pytest.fixture
def quarterly_data():
    return pd.DataFrame({
        "metric": [
            "revenue", "revenue", "revenue",
            "revenue", "revenue",
            "net_income", "net_income", "net_income",
            "net_income", "net_income"
        ],
        "reporting_period": [
            "2024-03-31", "2024-06-30", "2025-03-31",
            "2025-06-30", "2025-09-30",
            "2024-03-31", "2024-06-30", "2025-03-31",
            "2025-06-30", "2025-09-30"
        ],
        "value": [
            100, 120, 150, 180, 200,
            10, 12, 15, 18, 20
        ],
        "frequency": ["quarterly"] * 10
    })

def test_quarterly_yoy_growth(quarterly_data):
    result = calculate_growth(quarterly_data)

    row = result[
        (result["metric"] == "revenue")
        & (result["reporting_period"] == pd.Timestamp("2025-03-31"))
    ].iloc[0]

    assert row["yoy_growth_pct"] == pytest.approx(50.0)

def test_quarterly_qoq_growth(quarterly_data):
    result = calculate_growth(quarterly_data)

    row = result[
        (result["metric"] == "revenue")
        & (result["reporting_period"] == pd.Timestamp("2025-06-30"))
    ].iloc[0]

    assert row["qoq_growth_pct"] == pytest.approx(20.0)

def test_net_profit_yoy_growth(quarterly_data):
    result = calculate_growth(quarterly_data)

    row = result[
        (result["metric"] == "net_income")
        & (result["reporting_period"] == pd.Timestamp("2025-03-31"))
    ].iloc[0]

    assert row["yoy_growth_pct"] == pytest.approx(50.0)

def test_missing_comparison_period_returns_none(quarterly_data):
    result = calculate_growth(quarterly_data)

    row = result[
        (result["metric"] == "revenue")
        & (result["reporting_period"] == pd.Timestamp("2024-03-31"))
    ].iloc[0]

    assert pd.isna(row["yoy_growth_pct"])
    assert pd.isna(row["qoq_growth_pct"])

def test_zero_previous_value_returns_none():
    data = pd.DataFrame({
        "metric": ["revenue", "revenue"],
        "reporting_period": ["2024-03-31", "2025-03-31"],
        "value": [0, 100],
        "frequency": ["quarterly", "quarterly"]
    })

    result = calculate_growth(data)

    row = result.iloc[1]

    assert row["yoy_growth_pct"] is None

def test_annual_yoy_growth():
    data = pd.DataFrame({
        "metric": ["revenue", "revenue"],
        "reporting_period": ["2024-03-31", "2025-03-31"],
        "value": [100, 125],
        "frequency": ["annual", "annual"]
    })

    result = calculate_growth(data)

    assert result.iloc[1]["yoy_growth_pct"] == pytest.approx(25.0)
    assert result.iloc[1]["qoq_growth_pct"] is None

def test_rejects_non_dataframe():
    with pytest.raises(TypeError):
        calculate_growth("invalid")

def test_rejects_missing_columns():
    data = pd.DataFrame({"metric": ["revenue"]})

    with pytest.raises(ValueError, match="Missing required columns"):
        calculate_growth(data)

def test_rejects_duplicate_records():
    data = pd.DataFrame({
        "metric": ["revenue", "revenue"],
        "reporting_period": ["2025-03-31", "2025-03-31"],
        "value": [100, 100],
        "frequency": ["annual", "annual"]
    })

    with pytest.raises(ValueError, match="Duplicate"):
        calculate_growth(data)

def test_ignores_unrelated_metrics():
    data = pd.DataFrame({
        "metric": ["total_assets"],
        "reporting_period": ["2025-03-31"],
        "value": [500],
        "frequency": ["annual"]
    })

    with pytest.raises(ValueError, match="No revenue or net income"):
        calculate_growth(data)
