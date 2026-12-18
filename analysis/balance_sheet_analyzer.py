import pandas as pd

def calculate_balance_sheet_ratios(balance_statement):
    """
    Calculate leverage and liquidity ratios from a normalized
    balance sheet.

    Ratios are calculated only when the required metrics exist.
    """

    if not isinstance(balance_statement, pd.DataFrame):
        raise TypeError("Balance statement must be a pandas DataFrame.")
    required_columns = {"metric", "reporting_period", "value"}
    if not required_columns.issubset(balance_statement.columns):
        raise ValueError("Balance statement is missing required columns.")

    results = []

    for period, group in balance_statement.groupby("reporting_period"):

        metrics = group.set_index("metric")["value"]

        def get_value(metric):
            value = metrics.get(metric)

            if value is None or pd.isna(value):
                return None

            return float(value)

        total_debt = get_value("total_debt")
        equity = get_value("shareholders_equity")
        current_assets = get_value("current_assets")
        current_liabilities = get_value("current_liabilities")
        inventory = get_value("inventory")

        debt_to_equity = None

        if total_debt is not None and equity is not None and equity != 0:
            debt_to_equity = total_debt / equity

        current_ratio = None

        if current_assets is not None and current_liabilities is not None:
            if current_liabilities != 0:
                current_ratio = current_assets / current_liabilities

        quick_ratio = None

        if (
            current_assets is not None
            and current_liabilities is not None
            and current_liabilities != 0
        ):
            quick_assets = current_assets

            if inventory is not None:
                quick_assets -= inventory

            quick_ratio = quick_assets / current_liabilities

        results.append({
            "reporting_period": period,
            "debt_to_equity": debt_to_equity,
            "current_ratio": current_ratio,
            "quick_ratio": quick_ratio,
        })

    return pd.DataFrame(results)
