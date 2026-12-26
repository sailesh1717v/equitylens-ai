import pandas as pd
from intelligence.technical_scoring_knowledge import TECHNICAL_SCORING_RULES

def _serialize_data(data, max_rows=8):
    if isinstance(data, pd.DataFrame):
        if data.empty:
            return "No data available."
        selected = data.head(max_rows)
        rows = []
        for _, row in selected.iterrows():
            rows.append("; ".join(
                f"{column}: {value}"
                for column, value in row.items()
            ))
        return "\n".join(rows)
    if isinstance(data, dict):
        excluded_keys = {"historical_data", "financial_statements"}
        return "\n".join(
            f"{key}: {_serialize_data(value)}"
            for key, value in data.items()
            if key not in excluded_keys
        )
    if isinstance(data, (list, tuple)):
        return "\n".join(_serialize_data(item) for item in data[:10])
    if data is None:
        return "Not available."

    return str(data)

def build_copilot_context(session_state):
    context_parts = [
        "EQUITYLENS TECHNICAL SCORING IMPLEMENTATION:\n"
        + TECHNICAL_SCORING_RULES
    ]

    peer_comparison = session_state.get("peer_comparison_results")
    peer_symbols = session_state.get("peer_comparison_symbols")

    if peer_comparison is not None:
        if isinstance(peer_comparison, pd.DataFrame):
            peer_data = peer_comparison.to_string(index=False)
        else:
            peer_data = _serialize_data(peer_comparison)

        context_parts.append(
            "PEER COMPANY COMPARISON RESULTS:\n"
            f"Companies: {peer_symbols}\n"
            f"Actual comparison metrics:\n{peer_data}"
        )

    for key, label in [
        ("market_results", "TECHNICAL SCREENER RESULTS"),
        ("financial_results", "FINANCIAL STRENGTH RESULTS"),
        ("company_research_data", "COMPANY RESEARCH DATA"),
        ("company_valuation_data", "COMPANY VALUATION DATA"),
    ]:
        data = session_state.get(key)
        if data is not None:
            context_parts.append(
                f"{label}:\n{_serialize_data(data, max_rows=8)}"
            )

    research_symbol = session_state.get("company_research_symbol")
    if research_symbol:
        context_parts.append(f"CURRENT RESEARCH COMPANY: {research_symbol}")

    return "\n\n".join(context_parts)[:20000]
