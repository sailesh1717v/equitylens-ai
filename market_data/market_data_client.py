import yfinance as yf
import pandas as pd

def _to_yahoo_symbol(symbol):
    """Convert an Indian NSE symbol to Yahoo Finance format."""

    if not symbol or not symbol.strip():
        raise ValueError("Stock symbol cannot be empty.")

    symbol = symbol.strip().upper()

    if "." not in symbol:
        symbol = f"{symbol}.NS"

    return symbol

def fetch_historical_data(symbol, period="1y", interval="1d"):
    """
    Fetch historical stock market data using Yahoo Finance.

    Args:
        symbol: Yahoo Finance ticker symbol, e.g. INFY.NS
        period: Historical period, e.g. 1mo, 3mo, 6mo, 1y, 5y
        interval: Data interval, e.g. 1d, 1wk, 1mo

    Returns:
        pandas DataFrame containing OHLCV data.
    """

    if not symbol or not symbol.strip():
        raise ValueError("Stock symbol cannot be empty.")

    try:
        ticker = yf.Ticker(_to_yahoo_symbol(symbol))

        data = ticker.history(
            period=period,
            interval=interval,
            auto_adjust=False
        )

        if data.empty:
            raise ValueError(
                f"No historical data found for symbol: {symbol}"
            )

        required_columns = [
            "Open", "High", "Low", "Close", "Volume"
        ]

        missing_columns = [
            column for column in required_columns
            if column not in data.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Missing market data columns: {missing_columns}"
            )

        return data[required_columns].copy()

    except ValueError:
        raise

    except Exception as error:
        raise RuntimeError(
            f"Failed to fetch market data for {symbol}: {error}"
        ) from error


def fetch_company_profile(symbol):
    if not symbol or not symbol.strip():
        raise ValueError("Stock symbol cannot be empty.")

    try:
        ticker = yf.Ticker(_to_yahoo_symbol(symbol))
        info = ticker.info

        if not info:
            raise ValueError(
                f"No company profile found for symbol: {symbol}"
            )

        fields = [
            "longName",
            "symbol",
            "sector",
            "industry",
            "website",
            "marketCap",
            "currency",
            "country",
            "exchange",
            "trailingPE",
            "forwardPE",
            "priceToBook",
            "pegRatio",
            "priceToSalesTrailing12Months",
            "enterpriseValue",
            "enterpriseToEbitda",
            "dividendYield",
            "profitMargins",
        ]

        profile = {
            field: info.get(field)
            for field in fields
        }

        if not profile["longName"]:
            raise ValueError(
                f"Company name unavailable for symbol: {symbol}"
            )

        return profile

    except ValueError:
        raise

    except Exception as error:
        raise RuntimeError(
            f"Failed to fetch company profile for {symbol}: {error}"
        ) from error

def fetch_financial_statements(
    symbol,
    statement="income",
    frequency="annual"
):
    """Fetch annual or quarterly financial statements."""

    if not symbol or not symbol.strip():
        raise ValueError("Stock symbol cannot be empty.")

    statement_properties = {
        "income": {
            "annual": "income_stmt",
            "quarterly": "quarterly_income_stmt"
        },
        "balance": {
            "annual": "balance_sheet",
            "quarterly": "quarterly_balance_sheet"
        },
        "cashflow": {
            "annual": "cashflow",
            "quarterly": "quarterly_cashflow"
        }
    }

    if statement not in statement_properties:
        raise ValueError(
            "Invalid statement. Use income, balance or cashflow."
        )

    if frequency not in ("annual", "quarterly"):
        raise ValueError(
            "Frequency must be annual or quarterly."
        )

    property_name = statement_properties[statement][frequency]

    try:
        ticker = yf.Ticker(_to_yahoo_symbol(symbol))
        data = getattr(ticker, property_name)

        if data is None or data.empty:
            raise ValueError(
                f"No {frequency} {statement} statement found for {symbol}."
            )

        return data.copy()

    except ValueError:
        raise

    except Exception as error:
        raise RuntimeError(
            f"Failed to fetch {statement} statement for {symbol}: {error}"
        ) from error
