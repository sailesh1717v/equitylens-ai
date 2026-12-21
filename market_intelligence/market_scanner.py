import pandas as pd
from market_intelligence.market_batch_fetcher import fetch_market_batch
from market_intelligence.market_universe import get_market_symbols
from market_intelligence.market_indicators import calculate_indicators,classify_stock
from market_intelligence.market_ranking import rank_market_stocks

def scan_stock(symbol, history):
    """Calculate technical indicators and classify a stock."""

    try:
        if not isinstance(history, pd.DataFrame):
            return None

        if history.empty or len(history) < 60:
            return None

        data = calculate_indicators(history)

        if data.empty:
            return None

        latest = data.iloc[-1]

        required_columns = [
            "Close",
            "EMA_20",
            "EMA_50",
            "RSI_14",
            "VOLUME_RATIO",
            "CHANGE_PCT",
        ]

        if any(
            pd.isna(latest[column])
            for column in required_columns
        ):
            return None

        signals = classify_stock(latest)

        return {
            "symbol": symbol.replace(".NS", ""),
            "date": str(data.index[-1].date()),
            "close": round(float(latest["Close"]), 2),
            "change_pct": round(float(latest["CHANGE_PCT"]), 2),
            "ema_20": round(float(latest["EMA_20"]), 2),
            "ema_50": round(float(latest["EMA_50"]), 2),
            "rsi_14": round(float(latest["RSI_14"]), 2),
            "volume_ratio": round(
                float(latest["VOLUME_RATIO"]), 2
            ),
            "momentum": signals["momentum"],
            "breakout": signals["breakout"],
            "volume_breakout": signals["volume_breakout"],
        }

    except Exception as error:
        print(f"Failed to process {symbol}: {error}")
        return None

def scan_market(symbols=None, limit=None):
    """Fetch market data, scan stocks, and rank results."""

    if limit is not None:
        if not isinstance(limit, int) or limit < 0:
            raise ValueError("limit must be a non-negative integer")

    if symbols is None:
        symbols = get_market_symbols()

    if isinstance(symbols, str):
        raise ValueError("symbols must be a list of stock symbols")

    symbols = list(dict.fromkeys(symbols))

    if limit is not None:
        symbols = symbols[:limit]

    if not symbols:
        return pd.DataFrame()

    print(f"Downloading market data for {len(symbols)} stocks...")

    market_data = fetch_market_batch(
        symbols,
        period="6mo",
        interval="1d",
    )

    print(f"Received data for {len(market_data)} stocks.")

    results = []

    for index, symbol in enumerate(symbols, start=1):
        print(f"Scanning {index}/{len(symbols)}: {symbol}")

        history = market_data.get(symbol)

        if history is None:
            print(f"Skipping {symbol}: no market data.")
            continue

        result = scan_stock(symbol, history)

        if result is not None:
            results.append(result)

    if not results:
        return pd.DataFrame()

    scanned_stocks = pd.DataFrame(results)

    print("Calculating market rankings...")

    return rank_market_stocks(scanned_stocks)

def get_signal_stocks(results, signal):
    """Return stocks matching a specific technical signal."""

    if (
        not isinstance(results, pd.DataFrame)
        or results.empty
        or signal not in results.columns
    ):
        return pd.DataFrame()

    return results[results[signal].eq(True)].copy()


if __name__ == "__main__":
    print("Starting EquityLens Market Screener...")

    results = scan_market(limit=10)

    if results.empty:
        print("No stock data retrieved.")

    else:
        print("\nRanked Market Stocks:")

        print(
            results[
                [
                    "rank",
                    "symbol",
                    "close",
                    "change_pct",
                    "rsi_14",
                    "volume_ratio",
                    "market_score",
                    "market_signal",
                    "score_reasons",
                ]
            ].to_string(index=False)
        )

        for signal, title, columns in [
            (
                "momentum",
                "Momentum Candidates",
                ["symbol", "close", "rsi_14", "market_score"],
            ),
            (
                "breakout",
                "Breakout Candidates",
                ["symbol", "close", "volume_ratio", "market_score"],
            ),
            (
                "volume_breakout",
                "Volume Breakout Candidates",
                ["symbol", "close", "volume_ratio", "market_score"],
            ),
        ]:
            print(f"\n{title}:")

            candidates = get_signal_stocks(results, signal)

            if candidates.empty:
                print("No candidates found.")
            else:
                print(candidates[columns].to_string(index=False))

    print("\nMarket Screener completed.")
