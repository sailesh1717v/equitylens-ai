import pandas as pd
from market_data.financial_data_service import fetch_company_financial_data
from analysis.financial_data_pipeline import process_financial_data

RESULT_COLUMNS = [
    "rank",
    "symbol",
    "company_name",
    "financial_score",
    "data_coverage_pct",
    "growth_score",
    "profitability_score",
    "returns_score",
    "leverage_score",
    "liquidity_score",
    "cash_flow_score",
    "strengths",
    "weaknesses",
]

def to_yahoo_symbol(symbol):
    """Convert an NSE symbol to its Yahoo Finance format."""

    symbol = str(symbol).strip().upper()

    if not symbol:
        raise ValueError("Stock symbol cannot be empty.")

    if symbol.endswith(".NS"):
        return symbol

    return f"{symbol}.NS"

def screen_financial_strength(market_results, limit=None):
    """
    Analyze financial strength for market-screened stocks
    and rank them using the existing financial score.
    """

    if not isinstance(market_results, pd.DataFrame):
        raise TypeError(
            "Market results must be a pandas DataFrame."
        )

    if limit is not None:
        if (
            not isinstance(limit, int)
            or isinstance(limit, bool)
            or limit < 0
        ):
            raise ValueError(
                "limit must be a non-negative integer."
            )

    if market_results.empty:
        return pd.DataFrame(columns=RESULT_COLUMNS)

    if "symbol" not in market_results.columns:
        raise ValueError(
            "Market results must contain a symbol column."
        )

    stocks = (
        market_results["symbol"]
        .dropna()
        .astype(str)
        .str.strip()
        .str.upper()
    )

    stocks = (
        stocks[stocks != ""]
        .drop_duplicates()
        .tolist()
    )

    if limit is not None:
        stocks = stocks[:limit]

    if not stocks:
        return pd.DataFrame(columns=RESULT_COLUMNS)

    financial_results = []

    for index, symbol in enumerate(stocks, start=1):
        yahoo_symbol = to_yahoo_symbol(symbol)

        print(
            f"Financial analysis {index}/{len(stocks)}: "
            f"{yahoo_symbol}"
        )

        try:
            raw_data = fetch_company_financial_data(
                yahoo_symbol,
                frequency="annual",
                historical_period="1y",
            )

            if not isinstance(raw_data, dict):
                print(
                    f"Skipping {symbol}: invalid financial data."
                )
                continue

            analysis = process_financial_data(raw_data)

            if not isinstance(analysis, dict):
                continue

            score_data = analysis.get("financial_score")

            if not isinstance(score_data, dict):
                continue

            profile = analysis.get("profile", {})
            category_scores = score_data.get(
                "category_scores", {}
            )

            if not isinstance(profile, dict):
                profile = {}

            if not isinstance(category_scores, dict):
                category_scores = {}

            strengths = score_data.get("strengths", [])
            weaknesses = score_data.get("weaknesses", [])

            if not isinstance(strengths, list):
                strengths = []

            if not isinstance(weaknesses, list):
                weaknesses = []

            financial_results.append({
                "symbol": symbol,
                "company_name": profile.get(
                    "longName", symbol
                ),
                "financial_score": score_data.get(
                    "overall_score"
                ),
                "data_coverage_pct": score_data.get(
                    "data_coverage_pct"
                ),
                "growth_score": category_scores.get(
                    "growth"
                ),
                "profitability_score": category_scores.get(
                    "profitability"
                ),
                "returns_score": category_scores.get(
                    "returns"
                ),
                "leverage_score": category_scores.get(
                    "leverage"
                ),
                "liquidity_score": category_scores.get(
                    "liquidity"
                ),
                "cash_flow_score": category_scores.get(
                    "cash_flow"
                ),
                "strengths": ", ".join(
                    str(item) for item in strengths
                ),
                "weaknesses": ", ".join(
                    str(item) for item in weaknesses
                ),
            })

        except Exception as error:
            print(
                f"Could not analyze {symbol}: {error}"
            )

    if not financial_results:
        return pd.DataFrame(columns=RESULT_COLUMNS)

    results = pd.DataFrame(financial_results)

    results["financial_score"] = pd.to_numeric(
        results["financial_score"],
        errors="coerce",
    )

    results["data_coverage_pct"] = pd.to_numeric(
        results["data_coverage_pct"],
        errors="coerce",
    )

    results = results.replace(
        [float("inf"), float("-inf")],
        float("nan"),
    )

    results = results.dropna(
        subset=["financial_score"],
    )

    if results.empty:
        return pd.DataFrame(columns=RESULT_COLUMNS)

    results = results.sort_values(
        by=["financial_score", "data_coverage_pct"],
        ascending=[False, False],
        na_position="last",
    ).reset_index(drop=True)

    results.insert(
        0,
        "rank",
        range(1, len(results) + 1),
    )

    return results[RESULT_COLUMNS]
