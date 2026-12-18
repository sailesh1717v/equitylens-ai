import pandas as pd

REQUIRED_METRICS = {
    "revenue",
    "gross_profit",
    "operating_income",
    "net_income",
}

def calculate_profitability_ratios(income_statement):
    if not isinstance(income_statement, pd.DataFrame):
        raise TypeError("Income statement must be a pandas DataFrame.")

    required_columns = {"metric", "reporting_period", "value"}
    missing_columns = required_columns - set(income_statement.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )
    if income_statement.empty:
        raise ValueError("Income statement cannot be empty.")

    data = income_statement.copy()
    data["value"] = pd.to_numeric(data["value"], errors="coerce")
    data = data[data["metric"].isin(REQUIRED_METRICS)]

    if data.empty:
        raise ValueError("No required profitability metrics found.")

    data = data.dropna(subset=["value"])

    financials = data.pivot_table(
        index="reporting_period",
        columns="metric",
        values="value",
        aggfunc="first",
    ).reset_index()

    for metric in REQUIRED_METRICS:
        if metric not in financials.columns:
            financials[metric] = float("nan")

    financials["gross_profit_margin_pct"] = (
        financials["gross_profit"] / financials["revenue"] * 100
    )
    financials["operating_profit_margin_pct"] = (
        financials["operating_income"] / financials["revenue"] * 100
    )
    financials["net_profit_margin_pct"] = (
        financials["net_income"] / financials["revenue"] * 100
    )
    financials.loc[
        financials["revenue"] == 0,
        [
            "gross_profit_margin_pct",
            "operating_profit_margin_pct",
            "net_profit_margin_pct",
        ],
    ] = float("nan")
    return financials[
        [
            "reporting_period",
            "revenue",
            "gross_profit",
            "operating_income",
            "net_income",
            "gross_profit_margin_pct",
            "operating_profit_margin_pct",
            "net_profit_margin_pct",
        ]
    ].sort_values("reporting_period")
