import pandas as pd

REQUIRED_COLUMNS = [
    "close",
    "ema_20",
    "ema_50",
    "rsi_14",
    "volume_ratio",
    "change_pct",
]

def get_numeric_values(stock):
    """Extract and validate required numeric indicators."""

    values = pd.to_numeric(
        stock[REQUIRED_COLUMNS],
        errors="coerce"
    )

    if values.isna().any():
        return None

    if not values.map(lambda x: pd.notna(x) and abs(x) != float("inf")).all():
        return None

    return values

def calculate_market_score(stock):
    """Calculate technical market score out of 100."""

    values = get_numeric_values(stock)

    if values is None:
        return None

    close = values["close"]
    ema20 = values["ema_20"]
    ema50 = values["ema_50"]
    rsi = values["rsi_14"]
    volume_ratio = values["volume_ratio"]
    change_pct = values["change_pct"]

    score = 0

    if close > ema20:
        score += 10

    if ema20 > ema50:
        score += 10

    if close > ema20 > ema50:
        score += 10

    if 50 <= rsi <= 65:
        score += 25
    elif 45 <= rsi < 50 or 65 < rsi <= 70:
        score += 15
    elif 40 <= rsi < 45:
        score += 5

    if volume_ratio >= 2:
        score += 25
    elif volume_ratio >= 1.5:
        score += 20
    elif volume_ratio >= 1.2:
        score += 10
    elif volume_ratio >= 1:
        score += 5

    if change_pct >= 2:
        score += 20
    elif change_pct >= 1:
        score += 15
    elif change_pct > 0:
        score += 10
    elif change_pct >= -1:
        score += 5

    return min(score, 100)

def classify_market_signal(score):
    """Classify market score."""

    if pd.isna(score):
        return "Insufficient Data"

    if score >= 80:
        return "Strong"
    elif score >= 60:
        return "Moderate"
    else:
        return "Weak"

def generate_score_reasons(stock):
    """Explain the technical scoring conditions."""

    values = get_numeric_values(stock)

    if values is None:
        return "Insufficient indicator data"

    close = values["close"]
    ema20 = values["ema_20"]
    ema50 = values["ema_50"]
    rsi = values["rsi_14"]
    volume_ratio = values["volume_ratio"]
    change_pct = values["change_pct"]

    reasons = []

    if close > ema20:
        reasons.append("Price above EMA 20")

    if ema20 > ema50:
        reasons.append("EMA 20 above EMA 50")

    if close > ema20 > ema50:
        reasons.append("Strong bullish trend")

    if 50 <= rsi <= 65:
        reasons.append("Healthy RSI momentum")
    elif 45 <= rsi < 50 or 65 < rsi <= 70:
        reasons.append("Moderate RSI momentum")
    elif 40 <= rsi < 45:
        reasons.append("Weak RSI momentum")
    elif rsi > 70:
        reasons.append("RSI overbought warning")
    else:
        reasons.append("Low RSI momentum")

    if volume_ratio >= 2:
        reasons.append("Very high trading volume")
    elif volume_ratio >= 1.5:
        reasons.append("Above-average volume")
    elif volume_ratio >= 1.2:
        reasons.append("Increasing trading volume")

    if change_pct >= 2:
        reasons.append("Strong positive daily movement")
    elif change_pct >= 1:
        reasons.append("Positive daily movement")
    elif change_pct > 0:
        reasons.append("Slight positive daily movement")
    elif change_pct >= -1:
        reasons.append("Mild negative daily movement")
    else:
        reasons.append("Negative daily movement")

    return ", ".join(reasons)

def rank_market_stocks(results):
    """Calculate scores, signals, reasons, and rankings."""

    if not isinstance(results, pd.DataFrame):
        raise TypeError("Results must be a pandas DataFrame.")

    if results.empty:
        return results.copy()

    missing_columns = set(REQUIRED_COLUMNS) - set(results.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    ranked = results.copy()

    ranked["market_score"] = ranked.apply(
        calculate_market_score,
        axis=1
    )

    ranked["market_signal"] = ranked["market_score"].apply(
        classify_market_signal
    )

    ranked["score_reasons"] = ranked.apply(
        generate_score_reasons,
        axis=1
    )

    ranked = ranked.sort_values(
        by=["market_score", "volume_ratio", "change_pct"],
        ascending=[False, False, False],
        na_position="last"
    ).reset_index(drop=True)

    ranked.insert(0, "rank", range(1, len(ranked) + 1))

    return ranked

def get_top_market_stocks(results, minimum_score=60):
    """Return stocks meeting the minimum technical score."""

    ranked = rank_market_stocks(results)

    return ranked[
        ranked["market_score"].notna()
        & (ranked["market_score"] >= minimum_score)
    ].copy()
