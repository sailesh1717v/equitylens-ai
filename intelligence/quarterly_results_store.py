import json
from pathlib import Path

RESULTS_FILE = Path("data/quarterly_results.json")

def load_quarterly_results():
    if not RESULTS_FILE.exists():
        return {}

    try:
        with RESULTS_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            return {}

        for symbol, company_data in data.items():
            if "history" not in company_data:
                history = []

                if company_data.get("financial_statements"):
                    history.append({
                        "status": company_data.get("status", "success"),
                        "financial_statements": company_data["financial_statements"],
                    })

                company_data["history"] = history

        return data

    except (json.JSONDecodeError, OSError):
        return {}

def save_quarterly_results(results):
    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    existing = load_quarterly_results()

    for symbol, result in results.items():
        company_data = existing.get(symbol, {})
        history = company_data.get("history", [])
        history.append(result)

        existing[symbol] = {
            "status": result.get("status"),
            "history": history,
        }

    with RESULTS_FILE.open("w", encoding="utf-8") as file:
        json.dump(existing, file, indent=4, default=str)
