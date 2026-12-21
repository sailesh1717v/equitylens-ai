import pandas as pd
from market_data.financial_data_service import fetch_company_financial_data
from analysis.financial_analysis_pipeline import process_financial_data

def screen_financially_strong_stocks(
    symbols,
    min_score=70,
):
    """
    Screen stocks using EquityLens financial analysis engine.

    Parameters
    ----------
    symbols : list
        NSE stock symbols without the .NS suffix.
    min_score : float
        Minimum financial health score.

    Returns
    -------
    pandas.DataFrame
        Stocks passing the financial score threshold.
    """

    results = []

    for index, symbol in enumerate(symbols, start=1):

        print(f"Analyzing {index}/{len(symbols)}: {symbol}")

        try:

            market_symbol = f"{symbol}.NS"

            financial_data = fetch_company_financial_data(
                market_symbol,
                frequency="annual",
                historical_period="5y",
            )

            analysis = process_financial_data(
                financial_data
            )

            score_data = analysis.get("score", {})

            overall_score = score_data.get(
                "overall_score",
                0,
            )

            if overall_score >= min_score:

                results.append(
                    {
                        "symbol": symbol,
                        "financial_score": overall_score,
                        "strengths": ", ".join(
                            score_data.get(
                                "strengths",
                                [],
                            )
                        ),
                        "weaknesses": ", ".join(
                            score_data.get(
                                "weaknesses",
                                [],
                            )
                        ),
                    }
                )

        except Exception as error:

            print(
                f"Skipping {symbol}: {error}"
            )

    return pd.DataFrame(results).sort_values(
        "financial_score",
        ascending=False,
    ).reset_index(drop=True)