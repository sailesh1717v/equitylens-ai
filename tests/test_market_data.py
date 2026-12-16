import pandas as pd
import pytest
from market_data import market_data_client

def sample_market_data():
    return pd.DataFrame({
        "Open": [100.0, 105.0],
        "High": [110.0, 115.0],
        "Low": [95.0, 100.0],
        "Close": [108.0, 112.0],
        "Volume": [100000, 120000],
        "Dividends": [0.0, 0.0]
    })

def test_fetch_historical_data_success(monkeypatch):
    class MockTicker:
        def __init__(self, symbol):
            assert symbol == "INFY.NS"

        def history(self, **kwargs):
            assert kwargs["period"] == "1mo"
            return sample_market_data()

    monkeypatch.setattr(
        market_data_client.yf,
        "Ticker",
        MockTicker
    )

    result = market_data_client.fetch_historical_data(
        "INFY.NS",
        period="1mo"
    )

    assert len(result) == 2
    assert list(result.columns) == [
        "Open", "High", "Low", "Close", "Volume"
    ]

def test_empty_symbol():
    with pytest.raises(ValueError):
        market_data_client.fetch_historical_data(" ")

def test_no_historical_data(monkeypatch):
    class MockTicker:
        def __init__(self, symbol):
            pass

        def history(self, **kwargs):
            return pd.DataFrame()

    monkeypatch.setattr(
        market_data_client.yf,
        "Ticker",
        MockTicker
    )

    with pytest.raises(ValueError, match="No historical data"):
        market_data_client.fetch_historical_data("INFY.NS")

def test_api_error(monkeypatch):
    class MockTicker:
        def __init__(self, symbol):
            pass

        def history(self, **kwargs):
            raise ConnectionError("Network unavailable")

    monkeypatch.setattr(
        market_data_client.yf,
        "Ticker",
        MockTicker
    )

    with pytest.raises(RuntimeError, match="Failed to fetch"):
        market_data_client.fetch_historical_data("INFY.NS")

def test_fetch_company_profile(monkeypatch):
    class MockTicker:
        def __init__(self, symbol):
            assert symbol == "INFY.NS"

        @property
        def info(self):
            return {
                "longName": "Infosys Limited",
                "symbol": "INFY.NS",
                "sector": "Technology",
                "currency": "INR"
            }

    monkeypatch.setattr(
        market_data_client.yf,
        "Ticker",
        MockTicker
    )

    result = market_data_client.fetch_company_profile("INFY.NS")

    assert result["longName"] == "Infosys Limited"
    assert result["currency"] == "INR"

def test_company_profile_missing_name(monkeypatch):
    class MockTicker:
        def __init__(self, symbol):
            pass

        @property
        def info(self):
            return {"symbol": "INFY.NS"}

    monkeypatch.setattr(
        market_data_client.yf,
        "Ticker",
        MockTicker
    )

    with pytest.raises(ValueError, match="Company name unavailable"):
        market_data_client.fetch_company_profile("INFY.NS")

def test_fetch_annual_income_statement(monkeypatch):
    expected = pd.DataFrame({"2026": [1000]})

    class MockTicker:
        def __init__(self, symbol):
            pass

        @property
        def income_stmt(self):
            return expected

    monkeypatch.setattr(
        market_data_client.yf,
        "Ticker",
        MockTicker
    )

    result = market_data_client.fetch_financial_statements(
        "INFY.NS",
        statement="income",
        frequency="annual"
    )

    assert result.equals(expected)

def test_invalid_financial_statement():
    with pytest.raises(ValueError, match="Invalid statement"):
        market_data_client.fetch_financial_statements(
            "INFY.NS",
            statement="invalid"
        )

def test_empty_financial_statement(monkeypatch):
    class MockTicker:
        def __init__(self, symbol):
            pass

        @property
        def income_stmt(self):
            return pd.DataFrame()

    monkeypatch.setattr(
        market_data_client.yf,
        "Ticker",
        MockTicker
    )

    with pytest.raises(ValueError, match="No annual income statement"):
        market_data_client.fetch_financial_statements(
            "INFY.NS",
            statement="income",
            frequency="annual"
        )

def test_invalid_frequency():
    with pytest.raises(ValueError, match="Frequency must be"):
        market_data_client.fetch_financial_statements(
            "INFY.NS",
            statement="income",
            frequency="invalid"
        )

def test_financial_statement_api_error(monkeypatch):
    class MockTicker:
        def __init__(self, symbol):
            pass

        @property
        def income_stmt(self):
            raise ConnectionError("Network unavailable")

    monkeypatch.setattr(
        market_data_client.yf,
        "Ticker",
        MockTicker
    )

    with pytest.raises(RuntimeError, match="Failed to fetch"):
        market_data_client.fetch_financial_statements(
            "INFY.NS",
            statement="income",
            frequency="annual"
        )
