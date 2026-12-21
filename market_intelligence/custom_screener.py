import pandas as pd
from market_intelligence.market_ranking import rank_market_stocks

def apply_custom_filters(
    results,
    min_price=None,
    max_price=None,
    min_rsi=None,
    max_rsi=None,
    min_volume_ratio=None,
    min_score=None,
    market_signal=None,
    momentum=None,
    breakout=None,
    volume_breakout=None,
    above_ema20=None,
    above_ema50=None,
    sort_by="market_score",
    ascending=False,
):
    if not isinstance(results, pd.DataFrame):
        raise TypeError("Results must be a pandas DataFrame.")

    if results.empty:
        return results.copy()

    filtered = rank_market_stocks(results)

    required_columns = {
        "close",
        "rsi_14",
        "volume_ratio",
        "market_score",
        "market_signal",
        "momentum",
        "breakout",
        "volume_breakout",
        "ema_20",
        "ema_50",
        "change_pct",
    }

    missing_columns = required_columns - set(filtered.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    numeric_filters = {
        "min_price": min_price,
        "max_price": max_price,
        "min_rsi": min_rsi,
        "max_rsi": max_rsi,
        "min_volume_ratio": min_volume_ratio,
        "min_score": min_score,
    }

    for name, value in numeric_filters.items():
        if value is not None:
            if isinstance(value, bool) or not isinstance(
                value, (int, float)
            ):
                raise TypeError(f"{name} must be numeric.")

            if pd.isna(value):
                raise ValueError(f"{name} cannot be NaN.")

    if min_price is not None and max_price is not None:
        if min_price > max_price:
            raise ValueError("min_price cannot exceed max_price.")

    if min_rsi is not None and max_rsi is not None:
        if min_rsi > max_rsi:
            raise ValueError("min_rsi cannot exceed max_rsi.")

    if not isinstance(ascending, bool):
        raise TypeError("ascending must be a boolean.")

    if min_price is not None:
        filtered = filtered[filtered["close"] >= min_price]

    if max_price is not None:
        filtered = filtered[filtered["close"] <= max_price]

    if min_rsi is not None:
        filtered = filtered[filtered["rsi_14"] >= min_rsi]

    if max_rsi is not None:
        filtered = filtered[filtered["rsi_14"] <= max_rsi]

    if min_volume_ratio is not None:
        filtered = filtered[
            filtered["volume_ratio"] >= min_volume_ratio
        ]

    if min_score is not None:
        filtered = filtered[
            filtered["market_score"] >= min_score
        ]

    if market_signal is not None:
        filtered = filtered[
            filtered["market_signal"] == market_signal
        ]

    if momentum is not None:
        filtered = filtered[
            filtered["momentum"] == momentum
        ]

    if breakout is not None:
        filtered = filtered[
            filtered["breakout"] == breakout
        ]

    if volume_breakout is not None:
        filtered = filtered[
            filtered["volume_breakout"] == volume_breakout
        ]

    if above_ema20 is True:
        filtered = filtered[
            filtered["close"] > filtered["ema_20"]
        ]

    if above_ema50 is True:
        filtered = filtered[
            filtered["close"] > filtered["ema_50"]
        ]

    valid_sort_columns = [
        "market_score",
        "volume_ratio",
        "change_pct",
        "close",
        "rsi_14",
    ]

    if sort_by not in valid_sort_columns:
        raise ValueError(
            f"Invalid sort_by. Choose from: {valid_sort_columns}"
        )

    filtered = filtered.sort_values(
        by=sort_by,
        ascending=ascending,
        na_position="last",
    )

    return filtered.reset_index(drop=True)

def get_screener_summary(results):
    if not isinstance(results, pd.DataFrame):
        raise TypeError("Results must be a pandas DataFrame.")

    if results.empty:
        return {
            "stocks_found": 0,
            "symbols": [],
            "average_score": 0,
            "strong_stocks": 0,
            "moderate_stocks": 0,
            "weak_stocks": 0,
        }

    ranked = rank_market_stocks(results)

    required_columns = {
        "symbol",
        "market_score",
        "market_signal",
    }

    missing_columns = required_columns - set(ranked.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    scores = pd.to_numeric(
        ranked["market_score"],
        errors="coerce",
    )

    average_score = scores.mean()

    return {
        "stocks_found": len(ranked),
        "symbols": ranked["symbol"].tolist(),
        "average_score": (
            round(float(average_score), 2)
            if pd.notna(average_score)
            else 0
        ),
        "strong_stocks": int(
            (ranked["market_signal"] == "Strong").sum()
        ),
        "moderate_stocks": int(
            (ranked["market_signal"] == "Moderate").sum()
        ),
        "weak_stocks": int(
            (ranked["market_signal"] == "Weak").sum()
        ),
    }
