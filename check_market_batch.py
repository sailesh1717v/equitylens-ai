from market_intelligence.market_batch_fetcher import fetch_market_batch

symbols = [
    "INFY.NS",
    "TCS.NS",
    "RELIANCE.NS",
    "HDFCBANK.NS",
    "ICICIBANK.NS",
]

results = fetch_market_batch(symbols)

print("Stocks requested:", len(symbols))
print("Stocks received:", len(results))

for symbol, history in results.items():
    print(symbol, history.shape, history.index[-1].date())
