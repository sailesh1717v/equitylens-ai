import pandas as pd

def _get_metric_value(statement, metric, period):
    """Return a metric value for a specific reporting period."""
    rows = statement[
        (statement["metric"] == metric)
        & (statement["reporting_period"] == period)
    ]
    if rows.empty:
        return None

    value = pd.to_numeric(rows.iloc[0]["value"], errors="coerce")

    if pd.isna(value):
        return None

    return float(value)

def calculate_financial_health_ratios(income_statement, balance_statement):
    """
    Calculate ROE, ROCE, Debt-to-Equity, Current Ratio and Quick Ratio.

    ROE and ROCE use current-period balance sheet values as a
    simplified calculation. Average balances are preferable when
    previous-period values are available.
    """

    results = []

    periods = sorted(
        balance_statement["reporting_period"].dropna().unique()
    )

    for period in periods:
        net_income = _get_metric_value(
            income_statement, "net_income", period
        )
        operating_income = _get_metric_value(
            income_statement, "operating_income", period
        )
        equity = _get_metric_value(
            balance_statement, "shareholders_equity", period
        )
        total_debt = _get_metric_value(
            balance_statement, "total_debt", period
        )
        total_assets = _get_metric_value(
            balance_statement, "total_assets", period
        )
        current_assets = _get_metric_value(
            balance_statement, "current_assets", period
        )
        current_liabilities = _get_metric_value(
            balance_statement, "current_liabilities", period
        )
        inventory = _get_metric_value(
            balance_statement, "inventory", period
        )
        total_liabilities = _get_metric_value(
            balance_statement, "total_liabilities", period
        )
        capital_employed = None

        if total_assets is not None and current_liabilities is not None:
            capital_employed = total_assets - current_liabilities

        roe = (
            net_income / equity * 100
            if net_income is not None and equity is not None and equity > 0
            else None
        )

        roce = (
            operating_income / capital_employed * 100
            if operating_income is not None
            and capital_employed is not None
            and capital_employed > 0
            else None
        )

        debt_to_equity = (
            total_debt / equity
            if total_debt is not None and equity is not None and equity > 0
            else None
        )

        current_ratio = (
            current_assets / current_liabilities
            if current_assets is not None
            and current_liabilities is not None
            and current_liabilities > 0
            else None
        )

        quick_ratio = (
            (current_assets - (inventory or 0)) / current_liabilities
            if current_assets is not None
            and current_liabilities is not None
            and current_liabilities > 0
            else None
        )

        results.append({
            "reporting_period": period,
            "roe_pct": roe,
            "roce_pct": roce,
            "debt_to_equity": debt_to_equity,
            "current_ratio": current_ratio,
            "quick_ratio": quick_ratio,
        })

    return pd.DataFrame(results)
