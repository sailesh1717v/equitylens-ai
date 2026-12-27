def detect_financial_changes(comparison, thresholds=None):
    if thresholds is None:
        thresholds = {
            "revenue": -10,
            "net_income": -10,
            "operating_cash_flow": -15,
            "total_debt": 20,
        }

    alerts = []

    for statement_type, metrics in comparison.items():
        for metric, values in metrics.items():
            if not values:
                continue

            growth = values.get("growth_percent")

            if growth is None:
                continue

            if metric in thresholds and growth <= thresholds[metric]:
                alerts.append({
                    "statement": statement_type,
                    "metric": metric,
                    "growth_percent": growth,
                    "current": values.get("current"),
                    "previous": values.get("previous"),
                    "alert": "Significant financial change detected",
                })

    return alerts