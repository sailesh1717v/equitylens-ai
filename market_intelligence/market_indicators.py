import numpy as np
import pandas as pd

REQUIRED_COLUMNS = {"Close", "High", "Low", "Volume"}

def calculate_indicators(history):
    """
    Calculate technical indicators from historical OHLCV data.

    Required columns:
    Close, High, Low, Volume

    Returns:
        DataFrame containing technical indicators.
        Returns an empty DataFrame for invalid input.
    """

    if history is None or not isinstance(history, pd.DataFrame):
        return pd.DataFrame()

    if history.empty:
        return pd.DataFrame()

    missing_columns = REQUIRED_COLUMNS - set(history.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    data = history.copy()
    for column in REQUIRED_COLUMNS:
        data[column] = pd.to_numeric(
            data[column], errors="coerce"
        )

    data[list(REQUIRED_COLUMNS)] = data[
        list(REQUIRED_COLUMNS)
    ].replace([np.inf, -np.inf], np.nan)

    data["EMA_20"] = data["Close"].ewm(
        span=20, adjust=False
    ).mean()

    data["EMA_50"] = data["Close"].ewm(
        span=50, adjust=False
    ).mean()

    delta = data["Close"].diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(
        alpha=1 / 14,
        min_periods=14,
        adjust=False
    ).mean()

    avg_loss = loss.ewm(
        alpha=1 / 14,
        min_periods=14,
        adjust=False
    ).mean()

    rs = avg_gain / avg_loss

    data["RSI_14"] = 100 - (100 / (1 + rs))

    data.loc[
        (avg_loss == 0) & (avg_gain > 0),
        "RSI_14"
    ] = 100

    data.loc[
        (avg_gain == 0) & (avg_loss > 0),
        "RSI_14"
    ] = 0

    data.loc[
        (avg_gain == 0) & (avg_loss == 0),
        "RSI_14"
    ] = 50

    data["HIGH_20D"] = data["High"].rolling(
        window=20
    ).max().shift(1)

    data["AVG_VOLUME_20D"] = data["Volume"].rolling(
        window=20
    ).mean().shift(1)

    data["VOLUME_RATIO"] = (
        data["Volume"] / data["AVG_VOLUME_20D"]
    )

    data["CHANGE_PCT"] = data["Close"].pct_change() * 100

    indicator_columns = [
        "EMA_20",
        "EMA_50",
        "RSI_14",
        "HIGH_20D",
        "AVG_VOLUME_20D",
        "VOLUME_RATIO",
        "CHANGE_PCT",
    ]

    data[indicator_columns] = data[
        indicator_columns
    ].replace([np.inf, -np.inf], np.nan)

    return data

def classify_stock(latest):
    """
    Classify a stock using basic trend, momentum,
    breakout and volume conditions.
    """

    required_indicators = [
        "Close",
        "EMA_20",
        "EMA_50",
        "RSI_14",
        "HIGH_20D",
        "VOLUME_RATIO",
    ]

    if latest is None:
        return {
            "momentum": False,
            "breakout": False,
            "volume_breakout": False,
        }

    if any(
        pd.isna(latest.get(column))
        for column in required_indicators
    ):
        return {
            "momentum": False,
            "breakout": False,
            "volume_breakout": False,
        }

    close = latest["Close"]
    ema20 = latest["EMA_20"]
    ema50 = latest["EMA_50"]
    rsi = latest["RSI_14"]
    high20 = latest["HIGH_20D"]
    volume_ratio = latest["VOLUME_RATIO"]

    momentum = (
        close > ema20 > ema50
        and 50 < rsi < 70
    )

    breakout = (
        close > high20
        and volume_ratio >= 1.5
    )

    volume_breakout = (
        volume_ratio >= 2
        and close > ema20
    )

    return {
        "momentum": bool(momentum),
        "breakout": bool(breakout),
        "volume_breakout": bool(volume_breakout),
    }
