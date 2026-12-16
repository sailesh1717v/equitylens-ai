from market_data.market_data_client import (
    fetch_company_profile,
    fetch_historical_data,
    fetch_financial_statements,
)
from market_data.financial_data_normalizer import (
    normalize_financial_statement,
)

def fetch_company_financial_data(
    symbol,
    frequency="annual",
    historical_period="1y",
):
    """
    Fetch and normalize company market and financial data.

    Returns company profile, historical prices,
    and normalized income, balance sheet and cash flow data.
    """

    if not symbol or not symbol.strip():
        raise ValueError("Stock symbol cannot be empty.")

    symbol = symbol.strip().upper()
    profile = fetch_company_profile(symbol)
    currency = profile.get("currency")

    historical_data = fetch_historical_data(
        symbol,
        period=historical_period,
    )

    statements = {}
    for statement_type in ("income", "balance", "cashflow"):
        raw_statement = fetch_financial_statements(
            symbol,
            statement=statement_type,
            frequency=frequency,
        )
        normalized_statement = normalize_financial_statement(
            raw_statement,
            currency=currency,
            statement_type=statement_type,
            frequency=frequency,
        )
        statements[statement_type] = normalized_statement

    return {
        "symbol": symbol,
        "profile": profile,
        "historical_data": historical_data,
        "financial_statements": statements,
    }
