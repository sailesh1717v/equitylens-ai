import streamlit as st
import pandas as pd
import yfinance as yf
from market_intelligence.market_scanner import scan_market
from market_intelligence.custom_screener import apply_custom_filters
from market_intelligence.market_universe import load_market_universe
from market_intelligence.financial_strength_screener import screen_financial_strength

st.set_page_config(
    page_title="EquityLens AI | Market Intelligence",
    page_icon="📈",
    layout="wide",
)

st.title("📈 EquityLens AI")
st.subheader("NSE Market Intelligence & Stock Screener")

st.caption(
    "Technical screening, momentum detection, breakout analysis, "
    "volume intelligence and financial-strength evaluation."
)

st.sidebar.header("Market Intelligence")

section = st.sidebar.radio(
    "Choose Section",
    [
        "Technical Screener",
        "Financial Strength",
    ],
)

st.sidebar.divider()

scan_limit = st.sidebar.selectbox(
    "Stocks to Scan",
    [10, 25, 50],
    index=0,
)

st.sidebar.caption(
    "Larger scans take longer because market data is fetched "
    "from Yahoo Finance."
)

if section == "Technical Screener":

    st.sidebar.subheader("Technical Filters")

    screener_type = st.sidebar.selectbox(
        "Select Screener",
        [
            "All Scanned Stocks",
            "Momentum Stocks",
            "Breakout Stocks",
            "Volume Breakout Stocks",
            "Custom Screener",
        ],
    )

    if screener_type == "Custom Screener":

        st.sidebar.markdown("### Price Range")

        min_price = st.sidebar.number_input(
            "Minimum Price (₹)",
            min_value=0.0,
            value=100.0,
        )

        max_price = st.sidebar.number_input(
            "Maximum Price (₹)",
            min_value=0.0,
            value=5000.0,
        )

        st.sidebar.markdown("### RSI Range")

        min_rsi = st.sidebar.slider(
            "Minimum RSI",
            0,
            100,
            50,
        )

        max_rsi = st.sidebar.slider(
            "Maximum RSI",
            0,
            100,
            70,
        )

        min_volume_ratio = st.sidebar.slider(
            "Minimum Volume Ratio",
            0.0,
            5.0,
            1.2,
        )

        min_score = st.sidebar.slider(
            "Minimum Technical Score",
            0,
            100,
            60,
        )

        market_signal_filter = st.sidebar.selectbox(
            "Market Signal",
            ["All", "Strong", "Moderate", "Weak"],
        )

        momentum_filter = st.sidebar.selectbox(
            "Momentum Signal",
            ["Any", "Yes", "No"],
        )

        breakout_filter = st.sidebar.selectbox(
            "Breakout Signal",
            ["Any", "Yes", "No"],
        )

        volume_breakout_filter = st.sidebar.selectbox(
            "Volume Breakout Signal",
            ["Any", "Yes", "No"],
        )

        above_ema20 = st.sidebar.checkbox(
            "Price above EMA 20",
            value=True,
        )

        above_ema50 = st.sidebar.checkbox(
            "Price above EMA 50",
            value=False,
        )
    st.sidebar.divider()
    st.sidebar.subheader("Ranking Options")

    sort_by = st.sidebar.selectbox(
        "Sort Results By",
        [
            "market_score",
            "volume_ratio",
            "change_pct",
            "close",
            "rsi_14",
        ],
        format_func=lambda value: {
            "market_score": "Technical Score",
            "volume_ratio": "Volume Ratio",
            "change_pct": "Daily Change",
            "close": "Stock Price",
            "rsi_14": "RSI",
        }[value],
    )

    sort_ascending = st.sidebar.checkbox(
        "Ascending Order",
        value=False,
    )

scan_button = st.sidebar.button(
    "🔍 Scan Market",
    type="primary",
    use_container_width=True,
)

@st.cache_data
def get_company_mapping():

    try:
        universe = load_market_universe()

        return dict(
            zip(
                universe["SYMBOL"],
                universe["NAME"],
            )
        )

    except Exception as error:
        print(f"Company mapping error: {error}")
        return {}

@st.cache_data(ttl=300)
def fetch_historical_stock_data(symbol):

    ticker = str(symbol).strip().upper()

    if not ticker.endswith(".NS"):
        ticker = ticker + ".NS"

    try:
        history = yf.download(
            ticker,
            period="6mo",
            interval="1d",
            auto_adjust=True,
            progress=False,
        )

    except Exception as error:
        print(f"Historical data error for {ticker}: {error}")
        return pd.DataFrame()

    if history.empty:
        return pd.DataFrame()

    if isinstance(history.columns, pd.MultiIndex):

        for level in range(history.columns.nlevels):

            level_values = [
                str(value).lower()
                for value in history.columns.get_level_values(level)
            ]

            if "close" in level_values:
                history.columns = history.columns.get_level_values(level)
                break

    history = history.copy()

    history.columns = [
        str(column).lower()
        for column in history.columns
    ]

    if "close" not in history.columns:
        return pd.DataFrame()

    history["ema_20"] = (
        history["close"]
        .ewm(span=20, adjust=False)
        .mean()
    )

    history["ema_50"] = (
        history["close"]
        .ewm(span=50, adjust=False)
        .mean()
    )

    delta = history["close"].diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    average_gain = gain.ewm(
        alpha=1 / 14,
        min_periods=14,
        adjust=False,
    ).mean()

    average_loss = loss.ewm(
        alpha=1 / 14,
        min_periods=14,
        adjust=False,
    ).mean()

    relative_strength = average_gain / average_loss

    history["rsi_14"] = 100 - (100 / (1 + relative_strength))

    history.loc[
        (average_loss == 0) & (average_gain > 0),
        "rsi_14",
    ] = 100

    history.loc[
        (average_gain == 0) & (average_loss > 0),
        "rsi_14",
    ] = 0

    history.loc[
        (average_gain == 0) & (average_loss == 0),
        "rsi_14",
    ] = 50

    return history.dropna(
        subset=["close", "ema_20", "ema_50"]
    )
if scan_button:

    if section == "Technical Screener":

        with st.spinner(
            "Scanning market and calculating technical indicators..."
        ):

            try:
                results = scan_market(
                    limit=scan_limit
                )

                st.session_state["market_results"] = results

                st.session_state.pop(
                    "financial_results",
                    None,
                )

            except Exception as error:
                st.error(f"Market scanning failed: {error}")

    else:

        with st.spinner(
            "Scanning stocks and evaluating financial strength..."
        ):

            try:
                market_results = scan_market(
                    limit=scan_limit
                )

                if market_results.empty:

                    st.session_state["financial_results"] = pd.DataFrame()

                else:

                    financial_results = screen_financial_strength(
                        market_results,
                        limit=scan_limit,
                    )

                    st.session_state[
                        "financial_results"
                    ] = financial_results

            except Exception as error:
                st.error(f"Financial screening failed: {error}")

if section == "Technical Screener":

    if "market_results" not in st.session_state:

        st.info(
            "Choose a screener from the sidebar and click "
            "'Scan Market' to retrieve stock data."
        )

    else:

        results = st.session_state["market_results"]

        if results.empty:

            st.warning(
                "No market data was retrieved."
            )

        else:

            company_mapping = get_company_mapping()

            results = results.copy()

            clean_symbols = (
                results["symbol"]
                .astype(str)
                .str.replace(".NS", "", regex=False)
            )

            results["company_name"] = (
                clean_symbols
                .map(company_mapping)
                .fillna("Company name unavailable")
            )
            if screener_type == "Momentum Stocks":

                filtered = results[
                    results["momentum"] == True
                ].copy()

            elif screener_type == "Breakout Stocks":

                filtered = results[
                    results["breakout"] == True
                ].copy()

            elif screener_type == "Volume Breakout Stocks":

                filtered = results[
                    results["volume_breakout"] == True
                ].copy()

            elif screener_type == "Custom Screener":

                if min_price > max_price:
                    st.error(
                        "Minimum price cannot exceed maximum price."
                    )
                    filtered = pd.DataFrame()

                elif min_rsi > max_rsi:
                    st.error(
                        "Minimum RSI cannot exceed maximum RSI."
                    )
                    filtered = pd.DataFrame()

                else:

                    custom_input = results.drop(
                        columns=[
                            "rank",
                            "market_score",
                            "market_signal",
                            "score_reasons",
                        ],
                        errors="ignore",
                    )

                    filtered = apply_custom_filters(
                        custom_input,
                        min_price=min_price,
                        max_price=max_price,
                        min_rsi=min_rsi,
                        max_rsi=max_rsi,
                        min_volume_ratio=min_volume_ratio,
                        min_score=min_score,
                        market_signal=(
                            None
                            if market_signal_filter == "All"
                            else market_signal_filter
                        ),
                        momentum=(
                            None
                            if momentum_filter == "Any"
                            else momentum_filter == "Yes"
                        ),
                        breakout=(
                            None
                            if breakout_filter == "Any"
                            else breakout_filter == "Yes"
                        ),
                        volume_breakout=(
                            None
                            if volume_breakout_filter == "Any"
                            else volume_breakout_filter == "Yes"
                        ),
                        above_ema20=above_ema20,
                        above_ema50=above_ema50,
                        sort_by=sort_by,
                        ascending=sort_ascending,
                    )

            else:

                filtered = results.copy()

            if (
                not filtered.empty
                and screener_type != "Custom Screener"
            ):

                filtered = filtered.sort_values(
                    by=sort_by,
                    ascending=sort_ascending,
                ).reset_index(drop=True)

            st.header(
                "Technical Market Screener"
            )

            col1, col2, col3, col4, col5 = st.columns(5)

            col1.metric(
                "Stocks Scanned",
                len(results),
            )

            col2.metric(
                "Matching Stocks",
                len(filtered),
            )

            col3.metric(
                "Average Technical Score",
                round(
                    results["market_score"].mean(),
                    2,
                ),
            )

            col4.metric(
                "Highest Technical Score",
                int(
                    results["market_score"].max()
                ),
            )

            col5.metric(
                "Strong Signals",
                int(
                    (results["market_signal"] == "Strong").sum()
                ),
            )

            st.divider()

            st.subheader(
                f"{screener_type} Results"
            )

            if filtered.empty:

                st.warning(
                    "No stocks match the selected conditions."
                )

            else:

                display_columns = [
                    "rank",
                    "symbol",
                    "company_name",
                    "date",
                    "close",
                    "change_pct",
                    "ema_20",
                    "ema_50",
                    "rsi_14",
                    "volume_ratio",
                    "market_score",
                    "market_signal",
                    "score_reasons",
                    "momentum",
                    "breakout",
                    "volume_breakout",
                ]

                available_columns = [
                    column
                    for column in display_columns
                    if column in filtered.columns
                ]

                st.dataframe(
                    filtered[available_columns],
                    use_container_width=True,
                    hide_index=True,
                )

                st.download_button(
                    "📥 Download Results as CSV",
                    data=filtered.to_csv(index=False),
                    file_name="equitylens_market_screener.csv",
                    mime="text/csv",
                )

                st.divider()

                st.header(
                    "📊 Stock Technical Analysis"
                )

                selected_symbol = st.selectbox(
                    "Select a stock to analyze",
                    filtered["symbol"].tolist(),
                )

                stock_data = filtered[
                    filtered["symbol"] == selected_symbol
                ].iloc[0]

                st.subheader(
                    f"{selected_symbol} — "
                    f"{stock_data['company_name']}"
                )

                detail_col1, detail_col2, detail_col3, detail_col4 = (
                    st.columns(4)
                )

                detail_col1.metric(
                    "Latest Price",
                    f"₹{stock_data['close']:.2f}",
                )

                detail_col2.metric(
                    "Daily Change",
                    f"{stock_data['change_pct']:.2f}%",
                )

                detail_col3.metric(
                    "Technical Score",
                    int(stock_data["market_score"]),
                )

                detail_col4.metric(
                    "Market Signal",
                    stock_data["market_signal"],
                )

                st.info(
                    f"Score explanation: {stock_data['score_reasons']}"
                )

                with st.spinner(
                    f"Fetching 6 months of data for {selected_symbol}..."
                ):

                    historical = fetch_historical_stock_data(
                        selected_symbol
                    )

                if historical.empty:

                    st.warning(
                        "Historical chart data is unavailable "
                        "for this stock."
                    )

                else:


                    st.subheader(
                        "Price and Trend Indicators"
                    )

                    price_chart = historical[
                        [
                            "close",
                            "ema_20",
                            "ema_50",
                        ]
                    ]

                    st.line_chart(
                        price_chart,
                        use_container_width=True,
                    )

                    st.caption(
                        "Close = historical closing price | "
                        "EMA 20 = short-term trend | "
                        "EMA 50 = medium-term trend"
                    )

                    st.subheader(
                        "Relative Strength Index (RSI 14)"
                    )

                    st.line_chart(
                        historical[["rsi_14"]],
                        use_container_width=True,
                    )

                    st.caption(
                        "RSI above 70 may indicate overbought conditions. "
                        "RSI below 30 may indicate oversold conditions. "
                        "These are not standalone trading signals."
                    )
                    if "volume" in historical.columns:

                        st.subheader(
                            "Historical Trading Volume"
                        )

                        st.bar_chart(
                            historical[["volume"]],
                            use_container_width=True,
                        )
                st.subheader(
                    "Technical Signals"
                )

                signals = []

                if stock_data["momentum"]:
                    signals.append("Momentum detected")

                if stock_data["breakout"]:
                    signals.append("Breakout detected")

                if stock_data["volume_breakout"]:
                    signals.append("Volume breakout detected")

                if not signals:
                    signals.append("No active technical signals")

                for signal in signals:
                    st.write(f"• {signal}")

elif section == "Financial Strength":

    st.header(
        "🏦 Financial Strength Screener"
    )

    st.caption(
        "Ranks scanned stocks using EquityLens AI's "
        "existing financial analysis pipeline."
    )

    if "financial_results" not in st.session_state:

        st.info(
            "Click 'Scan Market' to retrieve stocks and "
            "evaluate their financial strength."
        )

    else:

        financial_results = st.session_state[
            "financial_results"
        ]

        if financial_results.empty:

            st.warning(
                "No financial analysis results were generated."
            )

        else:

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Stocks Evaluated",
                len(financial_results),
            )

            col2.metric(
                "Average Financial Score",
                round(
                    financial_results["financial_score"].mean(),
                    2,
                ),
            )

            col3.metric(
                "Highest Financial Score",
                round(
                    financial_results["financial_score"].max(),
                    2,
                ),
            )

            st.divider()

            st.subheader(
                "Financial Strength Rankings"
            )

            st.dataframe(
                financial_results,
                use_container_width=True,
                hide_index=True,
            )

            st.download_button(
                "📥 Download Financial Rankings",
                data=financial_results.to_csv(index=False),
                file_name="equitylens_financial_strength.csv",
                mime="text/csv",
            )

            st.divider()


            selected_symbol = st.selectbox(
                "Select Stock for Financial Review",
                financial_results["symbol"].tolist(),
            )

            selected_data = financial_results[
                financial_results["symbol"] == selected_symbol
            ].iloc[0]

            st.subheader(
                f"{selected_symbol} — "
                f"{selected_data['company_name']}"
            )

            financial_col1, financial_col2 = st.columns(2)

            financial_col1.metric(
                "Financial Strength Score",
                selected_data["financial_score"],
            )

            financial_col2.metric(
                "Data Coverage",
                f"{selected_data['data_coverage_pct']}%",
            )

            st.write(
                "**Strengths:**",
                selected_data["strengths"],
            )

            st.write(
                "**Weaknesses:**",
                selected_data["weaknesses"],
            )

            st.subheader(
                "Category Scores"
            )

            category_columns = [
                "growth_score",
                "profitability_score",
                "returns_score",
                "leverage_score",
                "liquidity_score",
                "cash_flow_score",
            ]

            available_category_columns = [
                column
                for column in category_columns
                if column in financial_results.columns
            ]

            if available_category_columns:

                category_data = selected_data[
                    available_category_columns
                ]

                st.bar_chart(
                    category_data,
                    use_container_width=True,
                )

            else:

                st.info(
                    "Category-level scores are not available."
                )

st.divider()

st.caption(
    "EquityLens AI | Rule-based market and financial research. "
    "Technical and financial scores are analytical indicators, "
    "not guaranteed returns or investment advice. "
    "Market data availability depends on the data provider."
)
