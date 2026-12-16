import pandas as pd
import pytest
from market_data import financial_data_service as service

def test_fetch_company_financial_data_success(monkeypatch):
    monkeypatch.setattr(
        service,
        "fetch_company_profile",
        lambda symbol: {
            "longName": "Infosys Limited",
            "symbol": symbol,
            "currency": "INR",
        },
    )

    monkeypatch.setattr(
        service,
        "fetch_historical_data",
        lambda symbol, period: pd.DataFrame({
            "Close": [1500, 1520]
        }),
    )

    monkeypatch.setattr(
        service,
        "fetch_financial_statements",
        lambda symbol, statement, frequency: pd.DataFrame(
            [[1000, 900]],
            index=["Total Revenue"],
            columns=["2025-03-31", "2024-03-31"],
        ),
    )

    result = service.fetch_company_financial_data("INFY.NS")

    assert result["symbol"] == "INFY.NS"
    assert result["profile"]["longName"] == "Infosys Limited"
    assert len(result["historical_data"]) == 2

    statements = result["financial_statements"]

    assert set(statements.keys()) == {
        "income", "balance", "cashflow"
    }

    assert statements["income"].iloc[0]["metric"] == "revenue"
    assert statements["balance"].iloc[0]["metric"] == "revenue"
    assert statements["cashflow"].iloc[0]["metric"] == "revenue"

def test_empty_symbol():
    with pytest.raises(ValueError):
        service.fetch_company_financial_data("")

def test_invalid_frequency_reaches_client(monkeypatch):
    def fake_profile(symbol):
        return {"currency": "INR"}

    monkeypatch.setattr(
        service, "fetch_company_profile", fake_profile
    )

    monkeypatch.setattr(
        service,
        "fetch_historical_data",
        lambda symbol, period: pd.DataFrame({"Close": [100]}),
    )

    with pytest.raises(ValueError):
        service.fetch_company_financial_data(
            "INFY.NS",
            frequency="invalid",
        )
