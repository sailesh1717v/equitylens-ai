import pandas as pd
from market_intelligence.custom_screener import apply_custom_filters,get_screener_summary

data = pd.DataFrame([
    {
        "symbol": "INFY",
        "close": 1500,
        "ema_20": 1480,
        "ema_50": 1450,
        "rsi_14": 60,
        "volume_ratio": 2.0,
        "change_pct": 2.5,
        "momentum": True,
        "breakout": True,
        "volume_breakout": True,
    },
    {
        "symbol": "TCS",
        "close": 3500,
        "ema_20": 3550,
        "ema_50": 3600,
        "rsi_14": 35,
        "volume_ratio": 0.8,
        "change_pct": -1.5,
        "momentum": False,
        "breakout": False,
        "volume_breakout": False,
    },
    {
        "symbol": "WIPRO",
        "close": 280,
        "ema_20": 275,
        "ema_50": 270,
        "rsi_14": 55,
        "volume_ratio": 1.5,
        "change_pct": 1.2,
        "momentum": True,
        "breakout": False,
        "volume_breakout": True,
    },
])


print("\nTesting minimum score filter...")
results = apply_custom_filters(data, min_score=60)
assert all(results["market_score"] >= 60)


print("\nTesting momentum filter...")
results = apply_custom_filters(data, momentum=True)
assert all(results["momentum"] == True)


print("\nTesting price filter...")
results = apply_custom_filters(data, min_price=1000)
assert all(results["close"] >= 1000)


print("\nTesting EMA 20 filter...")
results = apply_custom_filters(data, above_ema20=True)
assert all(results["close"] > results["ema_20"])


print("\nTesting Strong signal filter...")
results = apply_custom_filters(data, market_signal="Strong")
assert all(results["market_signal"] == "Strong")


print("\nTesting summary...")
summary = get_screener_summary(data)
assert summary["stocks_found"] == 3
assert "average_score" in summary
assert "strong_stocks" in summary


print("\nAll Custom Screener offline tests passed.")
