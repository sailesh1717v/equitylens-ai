from intelligence.quarterly_results_store import load_quarterly_results
from intelligence.earnings_comparison import compare_quarterly_statements
from intelligence.financial_change_detector import detect_financial_changes
from intelligence.earnings_summary_generator import generate_earnings_summary

def generate_earnings_intelligence():
    stored_results = load_quarterly_results()
    intelligence = {}

    for symbol, company_data in stored_results.items():
        history = company_data.get("history", [])

        if not history:
            intelligence[symbol] = {
                "status": "failed",
                "error": "No quarterly results available.",
            }
            continue

        if len(history) < 2:
            intelligence[symbol] = {
                "status": "insufficient_data",
                "message": "Collect quarterly results at least twice to compare.",
            }
            continue

        current = history[-1]
        previous = history[-2]

        if current.get("status") != "success" or previous.get("status") != "success":
            intelligence[symbol] = {
                "status": "failed",
                "error": "One of the stored collections failed.",
            }
            continue

        comparison = compare_quarterly_statements(
            current.get("financial_statements", {}),
            previous.get("financial_statements", {}),
        )

        alerts = detect_financial_changes(comparison)

        summary = generate_earnings_summary(
            symbol=symbol,
            comparison=comparison,
            alerts=alerts,
        )

        intelligence[symbol] = {
            "status": "success",
            "comparison": comparison,
            "alerts": alerts,
            "summary": summary,
        }

    return intelligence