from intelligence.watchlist_manager import load_watchlist
from intelligence.quarterly_results_store import save_quarterly_results
from market_data.financial_data_service import fetch_company_financial_data

def collect_quarterly_results():
    watchlist = load_watchlist()
    results = {}

    for symbol in watchlist:
        try:
            financial_data = fetch_company_financial_data(
                symbol,
                frequency="quarterly",
            )

            results[symbol] = {
                "status": "success",
                "financial_statements": financial_data["financial_statements"],
            }

        except Exception as error:
            results[symbol] = {
                "status": "failed",
                "error": str(error),
            }

    save_quarterly_results(results)

    return results