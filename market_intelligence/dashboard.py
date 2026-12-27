import streamlit as st
import pandas as pd
import yfinance as yf
from market_intelligence.market_scanner import scan_market
from market_intelligence.custom_screener import apply_custom_filters
from market_intelligence.market_universe import load_market_universe
from market_intelligence.financial_strength_screener import screen_financial_strength
from market_data.financial_data_service import fetch_company_financial_data
from analysis.financial_data_pipeline import process_financial_data
from analysis.company_research_insights import generate_company_insights
from analysis.peer_comparison import compare_companies
from intelligence.financial_copilot import answer_financial_question
from intelligence.financial_copilot_context import build_copilot_context
from intelligence.watchlist_manager import load_watchlist, add_company, remove_company

@st.cache_data(ttl=3600)
def fetch_valuation_data(symbol):
    ticker_symbol = str(symbol).strip().upper()
    if not ticker_symbol.endswith(".NS"):
        ticker_symbol += ".NS"

    try:
        info = yf.Ticker(ticker_symbol).info or {}
    except Exception as error:
        return {"error": str(error)}

    fields = {
        "current_price": info.get("currentPrice", info.get("regularMarketPrice")),
        "trailing_pe": info.get("trailingPE"),
        "forward_pe": info.get("forwardPE"),
        "price_to_book": info.get("priceToBook"),
        "earnings_yield_pct": None,
        "market_cap": info.get("marketCap"),
        "sector": info.get("sector", "Unavailable"),
        "industry": info.get("industry", "Unavailable"),
        "fifty_two_week_low": info.get("fiftyTwoWeekLow"),
        "fifty_two_week_high": info.get("fiftyTwoWeekHigh"),
        "currency": info.get("currency", "INR"),
    }

    pe = fields["trailing_pe"]
    if isinstance(pe, (int, float)) and pe > 0:
        fields["earnings_yield_pct"] = 100 / pe

    return fields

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

if "copilot_messages" not in st.session_state:
    st.session_state["copilot_messages"] = []


def submit_copilot_question():
    question = st.session_state.get("copilot_question", "").strip()
    if question:
        st.session_state["copilot_pending_question"] = question
        st.session_state["copilot_question"] = ""


@st.dialog("EquityLens AI Finance Copilot", width="large")
def finance_copilot_dialog():
    st.caption("Financial research assistant powered by EquityLens AI")

    available_context = []
    if st.session_state.get("market_results") is not None:
        available_context.append("Technical Screener")
    if st.session_state.get("financial_results") is not None:
        available_context.append("Financial Strength")
    if st.session_state.get("company_research_data") is not None:
        available_context.append("Company Research")
    if st.session_state.get("peer_comparison_results") is not None:
        available_context.append("Peer Comparison")

    if available_context:
        st.caption("Dashboard data loaded: " + " · ".join(available_context))
    else:
        st.caption("No dashboard results loaded yet. You can still ask general finance questions.")

    pending_question = st.session_state.pop("copilot_pending_question", None)

    if pending_question:
        st.session_state["copilot_messages"].append(
            {"role": "user", "content": pending_question}
        )
        context = build_copilot_context(st.session_state)
        with st.spinner("Analyzing your question and available dashboard data..."):
            try:
                answer = answer_financial_question(pending_question, context)
            except Exception as error:
                answer = f"Copilot couldn't complete the request: {error}"
        st.session_state["copilot_messages"].append(
            {"role": "assistant", "content": answer}
        )

    with st.container(height=420, border=True):
        if not st.session_state["copilot_messages"]:
            st.markdown("### Welcome to Finance Copilot")
            st.write("Ask about financial metrics, company research, screener signals, or loaded peer comparisons.")
            st.caption("Example: Compare INFY and TCS using the peer comparison data loaded in the dashboard.")
        else:
            for message in st.session_state["copilot_messages"]:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

    with st.form("copilot_chat_form", clear_on_submit=True):
        st.text_input(
            "Ask a financial question",
            placeholder="e.g. Compare INFY and TCS using the loaded financial data",
            key="copilot_question",
        )
        st.form_submit_button(
            "Send",
            type="primary",
            width="stretch",
            on_click=submit_copilot_question,
        )


if st.button("💬 Finance Copilot", key="copilot_toggle", type="primary"):
    finance_copilot_dialog()

st.sidebar.header("Market Intelligence")

section = st.sidebar.radio(
    "Choose Section",
    [
        "Technical Screener",
        "Financial Strength",
        "Company Research",
        "Earnings Intelligence",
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

    elif section == "Financial Strength":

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
elif section == "Company Research":

    st.header("Company Research")

    symbol = st.text_input(
        "Enter NSE Stock Symbol",
        placeholder="INFY or TCS",
    ).strip().upper()

    frequency = st.selectbox(
        "Financial Data Frequency",
        ["annual", "quarterly"],
    )
    st.subheader("Company Watchlist")

    watchlist_symbol = st.text_input(
        "Add NSE Symbol to Watchlist",
        placeholder="INFY or TCS",
        key="watchlist_add_symbol",
    ).strip().upper()

    if st.button("Add to Watchlist", key="watchlist_add_button"):
        if not watchlist_symbol:
            st.warning("Enter a stock symbol.")
        elif add_company(watchlist_symbol):
            st.success(f"{watchlist_symbol} added.")
        else:
            st.info("Symbol is already in watchlist.")

    watchlist = load_watchlist()

    if watchlist:
        for watch_symbol in watchlist:
            watch_col1, watch_col2 = st.columns([3, 1])
            watch_col1.write(watch_symbol)

            if watch_col2.button("Remove", key=f"remove_watchlist_{watch_symbol}"):
                remove_company(watch_symbol)
                st.rerun()
    else:
        st.caption("Your watchlist is empty.")

    st.divider()

    if st.button("Analyze Company", type="primary"):

        if not symbol:
            st.warning("Enter a stock symbol.")

        else:
            try:
                with st.spinner("Fetching company data and analyzing financials..."):

                    data = fetch_company_financial_data(
                        symbol,
                        frequency=frequency,
                        historical_period="5y",
                    )

                    data = process_financial_data(data)

                valuation_data = fetch_valuation_data(symbol)

                st.session_state["company_research_data"] = data
                st.session_state["company_valuation_data"] = valuation_data
                st.session_state["company_research_symbol"] = symbol

            except Exception as error:
                st.error(f"Research failed: {error}")

    if "company_research_data" in st.session_state:

        data = st.session_state["company_research_data"]

        st.subheader("Company Profile")

        profile = data.get("profile", {})

        profile_columns = st.columns(3)

        profile_items = list(profile.items())

        for index, (key, value) in enumerate(profile_items):
            with profile_columns[index % 3]:
                st.markdown(f"**{key.replace('_', ' ').title()}**")
                st.write(value)

        growth = data.get("growth_analysis")
        health = data.get("financial_health_analysis")
        cash_flow = data.get("cash_flow_analysis")

        def format_crore(value):
            if pd.isna(value):
                return "N/A"
            return f"₹{float(value) / 10000000:,.2f} Cr"

        st.subheader("Stock Valuation Analysis")
        st.caption(
            "Market valuation indicators from Yahoo Finance. Multiples vary by sector and business model; these metrics are not standalone buy or sell signals."
        )

        valuation = st.session_state.get("company_valuation_data", {})
        if valuation.get("error"):
            st.warning(f"Valuation data could not be retrieved: {valuation['error']}")
        elif valuation:
            def valuation_number(value, suffix="", decimals=2):
                if value is None or pd.isna(value):
                    return "N/A"
                return f"{float(value):,.{decimals}f}{suffix}"

            def valuation_crore(value):
                if value is None or pd.isna(value):
                    return "N/A"
                return f"₹{float(value) / 10000000:,.2f} Cr"

            val_cols = st.columns(4)
            val_cols[0].metric("Current Price", valuation_number(valuation.get("current_price"), " ₹"))
            val_cols[1].metric("Trailing P/E", valuation_number(valuation.get("trailing_pe")))
            val_cols[2].metric("Forward P/E", valuation_number(valuation.get("forward_pe")))
            val_cols[3].metric("Price / Book", valuation_number(valuation.get("price_to_book")))

            val_cols2 = st.columns(3)
            val_cols2[0].metric("Earnings Yield", valuation_number(valuation.get("earnings_yield_pct"), "%"))
            val_cols2[1].metric("Market Capitalization", valuation_crore(valuation.get("market_cap")))
            val_cols2[2].metric("Sector", valuation.get("sector") or "Unavailable")

            low = valuation.get("fifty_two_week_low")
            high = valuation.get("fifty_two_week_high")
            price = valuation.get("current_price")
            if all(isinstance(v, (int, float)) and pd.notna(v) for v in [low, high, price]) and high > low:
                range_position = (price - low) / (high - low) * 100
                st.write(f"**52-week price range:** ₹{low:,.2f} – ₹{high:,.2f}")
                st.progress(max(0.0, min(1.0, range_position / 100)))
                st.caption(f"Current price is about {range_position:.1f}% of the way from the 52-week low to high. This is price-range context, not historical valuation. ")

            pe = valuation.get("trailing_pe")
            pb = valuation.get("price_to_book")
            valuation_signals = []
            if isinstance(pe, (int, float)) and pd.notna(pe) and pe > 0:
                if pe < 15:
                    valuation_signals.append("Trailing P/E is relatively low under a broad screening threshold; check sector norms, earnings quality, and growth.")
                elif pe <= 35:
                    valuation_signals.append("Trailing P/E falls in a broad middle range; compare with sector peers and expected growth.")
                else:
                    valuation_signals.append("Trailing P/E is elevated under a broad screening threshold; strong future growth may already be priced in.")
            if isinstance(pb, (int, float)) and pd.notna(pb) and pb > 0:
                if pb < 1:
                    valuation_signals.append("Price-to-book is below 1; investigate asset quality, profitability, and possible market concerns.")
                elif pb <= 5:
                    valuation_signals.append("Price-to-book is in a broad middle range; its meaning depends heavily on industry and return on equity.")
                else:
                    valuation_signals.append("Price-to-book is elevated; assess whether returns and business quality justify the premium.")
            if valuation_signals:
                st.markdown("#### Valuation interpretation")
                for valuation_signal in valuation_signals:
                    st.write(f"- {valuation_signal}")
            else:
                st.info("P/E and P/B data are unavailable or unsuitable for a simple interpretation.")
            st.caption("Broad thresholds are educational screening heuristics, not sector-adjusted fair value estimates. Yahoo Finance data may be missing, delayed, or inconsistent.")
        else:
            st.info("Run Analyze Company to load valuation metrics.")

        st.subheader("Financial Snapshot")

        kpi_values = {}

        if isinstance(growth, pd.DataFrame) and not growth.empty:
            for metric in ["revenue", "net_income"]:
                metric_rows = growth[growth["metric"].astype(str).str.lower() == metric]
                if not metric_rows.empty:
                    metric_rows = metric_rows.sort_values("reporting_period")
                    kpi_values[metric] = metric_rows.iloc[-1]["value"]

        if isinstance(health, pd.DataFrame) and not health.empty:
            latest_health = health.sort_values("reporting_period").iloc[-1]
            for metric in ["roe_pct", "roce_pct", "debt_to_equity", "current_ratio"]:
                if metric in latest_health.index:
                    kpi_values[metric] = latest_health[metric]

        if isinstance(cash_flow, pd.DataFrame) and not cash_flow.empty:
            latest_cash_flow = cash_flow.sort_values("reporting_period").iloc[-1]
            if "free_cash_flow" in latest_cash_flow.index:
                kpi_values["free_cash_flow"] = latest_cash_flow["free_cash_flow"]

        kpi_labels = {
            "revenue": "Latest Revenue",
            "net_income": "Latest Net Income",
            "roe_pct": "ROE",
            "roce_pct": "ROCE",
            "debt_to_equity": "Debt / Equity",
            "current_ratio": "Current Ratio",
            "free_cash_flow": "Free Cash Flow",
        }

        kpi_items = list(kpi_values.items())

        if kpi_items:
            kpi_columns = st.columns(min(4, len(kpi_items)))

            for index, (metric, value) in enumerate(kpi_items):
                label = kpi_labels.get(metric, metric.replace("_", " ").title())

                if metric in ["revenue", "net_income", "free_cash_flow"]:
                    display_value = format_crore(value)
                elif pd.isna(value):
                    display_value = "N/A"
                elif metric.endswith("_pct"):
                    display_value = f"{float(value):.2f}%"
                else:
                    display_value = f"{float(value):.2f}"

                kpi_columns[index % len(kpi_columns)].metric(label, display_value)

        st.subheader("Historical Stock Prices")

        historical = data.get("historical_data")

        if isinstance(historical, pd.DataFrame) and not historical.empty:
            price_columns = [
                column for column in ["Close", "close", "Adj Close", "adj_close"]
                if column in historical.columns
            ]
            if price_columns:
                st.line_chart(historical[price_columns])
            else:
                st.line_chart(historical)

        st.subheader("Growth Analysis")

        if isinstance(growth, pd.DataFrame) and not growth.empty:
            st.dataframe(growth, use_container_width=True, hide_index=True)

            if {"metric", "reporting_period", "value"}.issubset(growth.columns):
                trend_data = growth[
                    growth["metric"].astype(str).str.lower().isin(["revenue", "net_income"])
                ].copy()

                if not trend_data.empty:
                    trend_data["value_crore"] = pd.to_numeric(
                        trend_data["value"], errors="coerce"
                    ) / 10000000

                    trend_chart = trend_data.pivot_table(
                        index="reporting_period",
                        columns="metric",
                        values="value_crore",
                        aggfunc="last",
                    ).sort_index()

                    if not trend_chart.empty:
                        st.subheader("Revenue and Net Income Trends")
                        st.line_chart(trend_chart)
                        st.caption("Values are shown in ₹ Crore.")

        st.subheader("Financial Health Analysis")

        if isinstance(health, pd.DataFrame) and not health.empty:
            st.dataframe(health, use_container_width=True, hide_index=True)

        st.subheader("Cash Flow Analysis")

        if isinstance(cash_flow, pd.DataFrame) and not cash_flow.empty:
            st.dataframe(cash_flow, use_container_width=True, hide_index=True)

        st.subheader("Financial Interpretation")

        if isinstance(health, pd.DataFrame) and not health.empty:
            latest_health = health.sort_values("reporting_period").iloc[-1]

            interpretations = []

            roe = latest_health.get("roe_pct")
            roce = latest_health.get("roce_pct")
            debt_equity = latest_health.get("debt_to_equity")
            current_ratio = latest_health.get("current_ratio")

            if pd.notna(roe):
                if roe >= 15:
                    interpretations.append("Strong return on equity.")
                elif roe >= 8:
                    interpretations.append("Moderate return on equity.")
                else:
                    interpretations.append("Low return on equity.")

            if pd.notna(roce):
                if roce >= 15:
                    interpretations.append("Good return generated from capital employed.")
                else:
                    interpretations.append("Capital efficiency needs further review.")

            if pd.notna(debt_equity):
                if debt_equity < 0.5:
                    interpretations.append("Low debt relative to equity.")
                elif debt_equity < 1:
                    interpretations.append("Moderate debt relative to equity.")
                else:
                    interpretations.append("High debt relative to equity.")

            if pd.notna(current_ratio):
                if current_ratio >= 1.5:
                    interpretations.append("Healthy short-term liquidity.")
                elif current_ratio >= 1:
                    interpretations.append("Short-term liquidity appears adequate.")
                else:
                    interpretations.append("Possible short-term liquidity pressure.")

            for interpretation in interpretations:
                st.write(f"• {interpretation}")

        else:
            st.info("Insufficient financial health data for interpretation.")

        if isinstance(cash_flow, pd.DataFrame) and not cash_flow.empty:
            latest_cash_flow = cash_flow.sort_values("reporting_period").iloc[-1]

            free_cash_flow = latest_cash_flow.get("free_cash_flow")
            net_income = latest_cash_flow.get("net_income")

            if pd.notna(free_cash_flow) and pd.notna(net_income):
                if free_cash_flow > 0:
                    st.success("Latest reported free cash flow is positive.")
                else:
                    st.warning("Latest reported free cash flow is negative.")

                if net_income > 0 and free_cash_flow > net_income:
                    st.info("Free cash flow exceeds net income.")
                elif net_income > 0 and free_cash_flow < net_income:
                    st.info("Free cash flow is below net income.")

        st.subheader("Financial Statements")

        statements = data.get("financial_statements", {})

        for statement_type, statement in statements.items():
            st.write(statement_type.replace("_", " ").title())

            if isinstance(statement, pd.DataFrame) and not statement.empty:
                statement_display = statement.copy()

                if "value" in statement_display.columns:
                    statement_display["value"] = pd.to_numeric(
                        statement_display["value"], errors="coerce"
                    ).apply(format_crore)

                st.dataframe(
                    statement_display,
                    use_container_width=True,
                    hide_index=True,
                )

        st.subheader("AI-Generated Company Research Insights")

        if "company_research_data" in st.session_state:
            research_data = st.session_state["company_research_data"]
            insights = generate_company_insights(research_data)

            st.markdown(f"### Overall Assessment: {insights['overall_assessment']}")

            if insights["strengths"]:
                st.markdown("#### Strengths")
                for item in insights["strengths"]:
                    st.success(item)

            if insights["risks"]:
                st.markdown("#### Risks")
                for item in insights["risks"]:
                    st.warning(item)

            if insights["insights"]:
                st.markdown("#### Financial Insights")
                for item in insights["insights"]:
                    st.info(item)

            if insights["investor_checks"]:
                st.markdown("#### Points to Investigate")
                for item in insights["investor_checks"]:
                    st.write(f"- {item}")
                    
            st.markdown(f"### Risk Level: {insights['risk_level']}")

            st.divider()
            st.subheader("Investment Research Summary")
            st.caption(
                "A rule-based summary of reported financial indicators. It is a research aid, not a buy/sell recommendation."
            )

            summary_evidence = []
            quality_points = []
            risk_points = []
            growth_signals = []

            latest_health = None
            if isinstance(health, pd.DataFrame) and not health.empty:
                latest_health = health.sort_values("reporting_period").iloc[-1]

            if latest_health is not None:
                roe_value = pd.to_numeric(latest_health.get("roe_pct"), errors="coerce")
                roce_value = pd.to_numeric(latest_health.get("roce_pct"), errors="coerce")
                debt_value = pd.to_numeric(latest_health.get("debt_to_equity"), errors="coerce")
                current_ratio_value = pd.to_numeric(latest_health.get("current_ratio"), errors="coerce")

                if pd.notna(roe_value):
                    if roe_value >= 15:
                        quality_points.append(1)
                        summary_evidence.append(f"ROE is strong at {roe_value:.2f}%.")
                    elif roe_value < 8:
                        quality_points.append(-1)
                        summary_evidence.append(f"ROE is relatively low at {roe_value:.2f}%.")
                    else:
                        summary_evidence.append(f"ROE is moderate at {roe_value:.2f}%.")

                if pd.notna(roce_value):
                    if roce_value >= 15:
                        quality_points.append(1)
                        summary_evidence.append(f"ROCE is healthy at {roce_value:.2f}%.")
                    elif roce_value < 8:
                        quality_points.append(-1)
                        summary_evidence.append(f"ROCE is low at {roce_value:.2f}%.")

                if pd.notna(debt_value):
                    if debt_value < 0.5:
                        quality_points.append(1)
                        summary_evidence.append(f"Debt-to-equity is low at {debt_value:.2f}.")
                    elif debt_value >= 1:
                        risk_points.append(1)
                        summary_evidence.append(f"Debt-to-equity is elevated at {debt_value:.2f}.")

                if pd.notna(current_ratio_value):
                    if current_ratio_value >= 1.5:
                        quality_points.append(1)
                        summary_evidence.append(f"Current ratio indicates reasonable liquidity at {current_ratio_value:.2f}.")
                    elif current_ratio_value < 1:
                        risk_points.append(1)
                        summary_evidence.append(f"Current ratio is below 1.0 ({current_ratio_value:.2f}), which may indicate liquidity pressure.")

            if isinstance(growth, pd.DataFrame) and not growth.empty and "yoy_growth_pct" in growth.columns:
                for growth_metric in ["revenue", "net_income"]:
                    growth_rows = growth[growth["metric"].astype(str).str.lower() == growth_metric]
                    growth_rows = growth_rows.dropna(subset=["yoy_growth_pct"])
                    if not growth_rows.empty:
                        latest_growth = pd.to_numeric(growth_rows.sort_values("reporting_period").iloc[-1]["yoy_growth_pct"], errors="coerce")
                        if pd.notna(latest_growth):
                            growth_signals.append(latest_growth)
                            summary_evidence.append(f"Latest {growth_metric.replace('_', ' ')} year-over-year growth is {latest_growth:.2f}%.")

            if isinstance(cash_flow, pd.DataFrame) and not cash_flow.empty and "free_cash_flow" in cash_flow.columns:
                latest_fcf = pd.to_numeric(cash_flow.sort_values("reporting_period").iloc[-1]["free_cash_flow"], errors="coerce")
                if pd.notna(latest_fcf):
                    if latest_fcf > 0:
                        quality_points.append(1)
                        summary_evidence.append("Latest reported free cash flow is positive.")
                    else:
                        risk_points.append(1)
                        summary_evidence.append("Latest reported free cash flow is negative.")

            quality_score = sum(quality_points)
            if quality_score >= 2:
                quality_label = "Strong indicators"
            elif quality_score <= -1:
                quality_label = "Needs attention"
            else:
                quality_label = "Mixed / moderate indicators"

            if growth_signals and all(value > 0 for value in growth_signals):
                growth_label = "Positive reported growth"
            elif growth_signals and all(value < 0 for value in growth_signals):
                growth_label = "Declining reported growth"
            elif growth_signals:
                growth_label = "Mixed growth signals"
            else:
                growth_label = "Growth data unavailable"

            risk_score = len(risk_points)
            if risk_score == 0 and str(insights.get("risk_level", "")).lower() in ["low", "low risk"]:
                risk_label = "Low based on available signals"
            elif risk_score >= 2 or str(insights.get("risk_level", "")).lower() in ["high", "high risk"]:
                risk_label = "Elevated - review risk factors"
            else:
                risk_label = "Moderate / requires further review"

            if quality_score >= 2 and growth_label == "Positive reported growth" and risk_score == 0:
                verdict = "Promising financial indicators; continue valuation and business research"
            elif quality_score <= -1 or risk_score >= 2 or growth_label == "Declining reported growth":
                verdict = "Several cautionary indicators; investigate before forming an investment view"
            else:
                verdict = "Mixed indicators; further research is needed"

            summary_col1, summary_col2, summary_col3 = st.columns(3)
            summary_col1.metric("Financial Quality", quality_label)
            summary_col2.metric("Growth Outlook", growth_label)
            summary_col3.metric("Financial Risk", risk_label)

            st.markdown(f"### Research Verdict: {verdict}")
            if summary_evidence:
                st.markdown("#### Evidence behind the summary")
                for evidence_item in summary_evidence:
                    st.write(f"- {evidence_item}")
            else:
                st.info("Not enough usable financial metrics to generate a summary. Review the data coverage and statements above.")
            st.caption("This rule-based summary uses available reported metrics. It does not evaluate share valuation, future events, or your personal risk profile.")


    st.divider()
    st.subheader("Peer Company Comparison")
    st.caption("Compare two NSE companies using the same financial data pipeline.")

    peer_col1, peer_col2 = st.columns(2)

    with peer_col1:
        peer_symbol_a = st.text_input(
            "First Company Symbol",
            value="INFY",
            key="peer_symbol_a",
        ).strip().upper()

    with peer_col2:
        peer_symbol_b = st.text_input(
            "Second Company Symbol",
            value="TCS",
            key="peer_symbol_b",
        ).strip().upper()

    if st.button("Compare Companies", key="compare_companies_button"):
        if not peer_symbol_a or not peer_symbol_b:
            st.warning("Enter both NSE stock symbols.")
        elif peer_symbol_a == peer_symbol_b:
            st.warning("Enter two different company symbols to compare.")
        else:
            try:
                with st.spinner("Fetching and comparing company financials..."):
                    peer_data_a = process_financial_data(
                        fetch_company_financial_data(
                            peer_symbol_a,
                            frequency=frequency,
                            historical_period="5y",
                        )
                    )
                    peer_data_b = process_financial_data(
                        fetch_company_financial_data(
                            peer_symbol_b,
                            frequency=frequency,
                            historical_period="5y",
                        )
                    )

                    def extract_peer_metrics(company_data):
                        metrics = {
                            "revenue_growth": None,
                            "net_income_growth": None,
                            "roe_pct": None,
                            "roce_pct": None,
                            "debt_to_equity": None,
                            "current_ratio": None,
                            "free_cash_flow": None,
                        }

                        company_growth = company_data.get("growth_analysis")
                        if isinstance(company_growth, pd.DataFrame) and not company_growth.empty:
                            for metric_name, output_name in [
                                ("revenue", "revenue_growth"),
                                ("net_income", "net_income_growth"),
                            ]:
                                metric_rows = company_growth[
                                    company_growth["metric"].astype(str).str.lower() == metric_name
                                ].copy()
                                if not metric_rows.empty and "yoy_growth_pct" in metric_rows.columns:
                                    metric_rows = metric_rows.sort_values("reporting_period")
                                    metrics[output_name] = metric_rows.iloc[-1]["yoy_growth_pct"]

                        company_health = company_data.get("financial_health_analysis")
                        if isinstance(company_health, pd.DataFrame) and not company_health.empty:
                            latest_health_row = company_health.sort_values("reporting_period").iloc[-1]
                            for metric_name in [
                                "roe_pct",
                                "roce_pct",
                                "debt_to_equity",
                                "current_ratio",
                            ]:
                                if metric_name in latest_health_row.index:
                                    metrics[metric_name] = latest_health_row[metric_name]

                        company_cash_flow = company_data.get("cash_flow_analysis")
                        if isinstance(company_cash_flow, pd.DataFrame) and not company_cash_flow.empty:
                            latest_cash_flow_row = company_cash_flow.sort_values("reporting_period").iloc[-1]
                            if "free_cash_flow" in latest_cash_flow_row.index:
                                metrics["free_cash_flow"] = latest_cash_flow_row["free_cash_flow"]

                        return metrics

                    comparison = compare_companies(
                        extract_peer_metrics(peer_data_a),
                        extract_peer_metrics(peer_data_b),
                    )
                    st.session_state["peer_comparison_results"] = comparison
                    st.session_state["peer_comparison_symbols"] = (
                        peer_symbol_a,
                        peer_symbol_b,
                    )
                    comparison = comparison.rename(
                        columns={
                            "Company A": peer_symbol_a,
                            "Company B": peer_symbol_b,
                        }
                    )
                    st.session_state["peer_comparison_results"] = comparison
                    st.session_state["peer_comparison_symbols"] = (
                        peer_symbol_a,
                        peer_symbol_b,
                    )
            except Exception as error:
                st.error(f"Company comparison failed: {error}")

    if "peer_comparison_results" in st.session_state:
        comparison_symbols = st.session_state.get("peer_comparison_symbols", ("Company A", "Company B"))
        st.subheader(
            f"{comparison_symbols[0]} vs {comparison_symbols[1]}"
        )

        comparison_display = st.session_state["peer_comparison_results"].copy()

        percentage_metrics = {
            "Revenue Growth",
            "Net Income Growth",
            "Roe Pct",
            "Roce Pct",
        }
        ratio_metrics = {
            "Debt To Equity",
            "Current Ratio",
        }

        for column in comparison_display.columns:
            if column == "Metric":
                continue

            def format_comparison_value(metric, value):
                if pd.isna(value):
                    return "N/A"

                numeric_value = pd.to_numeric(value, errors="coerce")
                if pd.isna(numeric_value):
                    return str(value)

                if metric in percentage_metrics:
                    return f"{numeric_value:.2f}%"

                if metric in ratio_metrics:
                    return f"{numeric_value:.2f}"

                if metric == "Free Cash Flow":
                    return f"₹{numeric_value / 10000000:,.2f} Cr"

                return f"{numeric_value:,.2f}"

            comparison_display[column] = comparison_display.apply(
                lambda row: format_comparison_value(row["Metric"], row[column]),
                axis=1,
            )

        st.dataframe(
            comparison_display,
            use_container_width=True,
            hide_index=True,
        )
        st.caption(
            "Growth, ROE and ROCE are shown as percentages. Debt-to-equity and current ratio are rounded to two decimals. "
            "Free cash flow is shown in ₹ Crore. Values use the latest available period; missing data is shown as N/A. "
            "This comparison is informational, not investment advice."
        )
elif section == "Earnings Intelligence":
    st.header("Earnings Intelligence")
    st.caption(
        "Collect quarterly financial statements for your watchlist, "
        "compare stored collections, and review significant changes."
    )

    from intelligence.quarterly_results_collector import collect_quarterly_results
    from intelligence.earnings_intelligence_service import generate_earnings_intelligence

    watchlist = load_watchlist()

    if not watchlist:
        st.info("Add companies to your watchlist in Company Research first.")
    else:
        st.write("Watchlist:", ", ".join(watchlist))

        action_col1, action_col2 = st.columns(2)

        if action_col1.button("Collect Quarterly Results", type="primary"):
            with st.spinner("Collecting quarterly financial data..."):
                try:
                    results = collect_quarterly_results()
                    st.session_state["quarterly_collection_results"] = results
                except Exception as error:
                    st.error(f"Quarterly collection failed: {error}")
                    results = {}

            for symbol, result in results.items():
                if result.get("status") == "success":
                    st.success(f"{symbol}: Quarterly data collected")
                else:
                    st.error(f"{symbol}: {result.get('error', 'Collection failed')}")

        if action_col2.button("Analyze Earnings Intelligence"):
            with st.spinner("Comparing stored quarterly results and detecting changes..."):
                try:
                    intelligence_results = generate_earnings_intelligence()
                    st.session_state["earnings_intelligence_results"] = intelligence_results
                except Exception as error:
                    st.error(f"Earnings analysis failed: {error}")

        intelligence_results = st.session_state.get("earnings_intelligence_results")

        if intelligence_results:
            st.divider()
            st.subheader("Earnings Analysis Results")

            for symbol, result in intelligence_results.items():
                with st.expander(f"{symbol} — {result.get('status', 'unknown').replace('_', ' ').title()}"):
                    status = result.get("status")

                    if status == "success":
                        comparison = result.get("comparison", {})
                        alerts = result.get("alerts", [])

                        st.markdown("#### Quarterly Financial Comparison")

                        comparison_rows = []
                        for statement_type, metrics in comparison.items():
                            for metric, values in metrics.items():
                                if not values:
                                    continue

                                comparison_rows.append({
                                    "Statement": statement_type.title(),
                                    "Metric": metric.replace("_", " ").title(),
                                    "Current": values.get("current"),
                                    "Previous": values.get("previous"),
                                    "Change": values.get("change"),
                                    "Growth %": values.get("growth_percent"),
                                })

                        if comparison_rows:
                            comparison_df = pd.DataFrame(comparison_rows)
                            st.dataframe(
                                comparison_df,
                                use_container_width=True,
                                hide_index=True,
                            )
                        else:
                            st.info("No comparable financial metrics were found in the stored results.")

                        st.markdown("#### Financial Change Alerts")

                        if alerts:
                            alerts_df = pd.DataFrame(alerts)
                            st.dataframe(
                                alerts_df,
                                use_container_width=True,
                                hide_index=True,
                            )
                        else:
                            st.success("No threshold-based financial change alerts detected.")

                    elif status == "insufficient_data":
                        st.info(result.get("message", "More quarterly collections are required to compare results."))

                    elif status == "failed":
                        st.error(result.get("error", "Earnings analysis failed."))

                    else:
                        st.warning("No earnings intelligence result is available for this company.")

            st.caption(
                "Comparisons and alerts depend on the stored provider data and collection history. "
                "They are analytical indicators, not investment advice."
            )

st.divider()

st.caption(
    "EquityLens AI | Rule-based market and financial research. "
    "Technical and financial scores are analytical indicators, "
    "not guaranteed returns or investment advice. "
    "Market data availability depends on the data provider."
)