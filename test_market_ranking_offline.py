import pandas as pd
from market_intelligence.market_ranking import rank_market_stocks

data = pd.DataFrame([
    {
        "symbol": "INFY",
        "close": 1500,
        "ema_20": 1480,
        "ema_50": 1450,
        "rsi_14": 60,
        "volume_ratio": 2.0,
        "change_pct": 2.5,
    },
    {
        "symbol": "TCS",
        "close": 3500,
        "ema_20": 3550,
        "ema_50": 3600,
        "rsi_14": 35,
        "volume_ratio": 0.8,
        "change_pct": -1.5,
    },
])

results = rank_market_stocks(data)

print(results[
    [
        "rank",
        "symbol",
        "market_score",
        "market_signal",
        "score_reasons",
    ]
].to_string(index=False))

assert results.iloc[0]["symbol"] == "INFY"
assert results.iloc[0]["market_score"] > results.iloc[1]["market_score"]
assert "market_signal" in results.columns
assert "score_reasons" in results.columns

print("\nOffline market ranking test passed.")
