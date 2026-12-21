import time
import yfinance as yf
import pandas as pd
from market_intelligence.market_cache import get_cached_history,save_cached_history

def fetch_market_batch(
    symbols,
    period="6mo",
    interval="1d",
    batch_size=10,
    retries=1,
):
    """
    Fetch stock history in small sequential batches.

    Uses the 24-hour CSV cache for the standard 6-month daily
    history. Other period/interval combinations bypass the cache.

    Returns:
        Dictionary mapping ticker symbols to DataFrames.
    """

    if not symbols:
        return {}

    if batch_size < 1:
        raise ValueError("batch_size must be at least 1")

    if retries < 0:
        raise ValueError("retries cannot be negative")

    symbols = list(dict.fromkeys(symbols))
    histories = {}

    use_cache = period == "6mo" and interval == "1d"

    missing_symbols = []

    for symbol in symbols:
        history = None

        if use_cache:
            history = get_cached_history(symbol)

        if history is not None and not history.empty:
            histories[symbol] = history
        else:
            missing_symbols.append(symbol)

    if use_cache:
        print(
            f"Loaded {len(histories)} stocks from cache. "
            f"Fetching {len(missing_symbols)} stocks."
        )

    for start in range(0, len(missing_symbols), batch_size):

        batch = missing_symbols[start:start + batch_size]

        print(
            f"Downloading batch {start // batch_size + 1}: "
            f"{len(batch)} stocks"
        )

        data = None

        for attempt in range(retries + 1):

            try:
                data = yf.download(
                    tickers=batch,
                    period=period,
                    interval=interval,
                    auto_adjust=True,
                    group_by="ticker",
                    threads=False,
                    progress=False,
                    timeout=20,
                )

                if data is not None and not data.empty:
                    break

            except Exception as error:
                print(
                    f"Download attempt {attempt + 1} failed: "
                    f"{type(error).__name__}: {error}"
                )

            if attempt < retries:
                time.sleep(2)

        if data is None or data.empty:
            print(f"Skipping batch {batch}: no data received.")
            continue

        for symbol in batch:

            try:
                if len(batch) == 1:
                    history = data.dropna(how="all")
                else:
                    history = data[symbol].dropna(how="all")

                if history.empty:
                    print(f"No data available for {symbol}")
                    continue

                histories[symbol] = history

                if use_cache:
                    save_cached_history(symbol, history)

            except (KeyError, TypeError):
                print(f"No data available for {symbol}")

    print(
        f"Market data received for "
        f"{len(histories)}/{len(symbols)} stocks."
    )

    return histories
