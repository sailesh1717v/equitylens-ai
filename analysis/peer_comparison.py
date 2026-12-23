import pandas as pd

def compare_companies(company_a, company_b):
    metrics = [
        "revenue_growth",
        "net_income_growth",
        "roe_pct",
        "roce_pct",
        "debt_to_equity",
        "current_ratio",
        "free_cash_flow",
    ]

    comparison = []

    for metric in metrics:
        value_a = company_a.get(metric)
        value_b = company_b.get(metric)

        comparison.append({
            "Metric": metric.replace("_", " ").title(),
            "Company A": value_a,
            "Company B": value_b,
        })

    return pd.DataFrame(comparison)