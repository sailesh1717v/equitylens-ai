import pandas as pd

REQUIRED_COLUMNS = {"metric", "reporting_period", "value"}

def calculate_cash_flow_analysis(
    cashflow_statement: pd.DataFrame,
    income_statement: pd.DataFrame,
) -> pd.DataFrame:
    """
    Calculate cash flow metrics for each reporting period.

    Metrics:
    - Operating Cash Flow
    - Capital Expenditure
    - Free Cash Flow
    - Net Income
    - Cash Conversion Ratio
    - Cash Flow vs Profit Assessment
    """

    if not isinstance(cashflow_statement, pd.DataFrame):
        raise TypeError("Cash flow statement must be a DataFrame.")
    if not isinstance(income_statement, pd.DataFrame):
        raise TypeError("Income statement must be a DataFrame.")

    for name, dataframe in [
        ("Cash flow statement", cashflow_statement),
        ("Income statement", income_statement),
    ]:
        missing_columns = REQUIRED_COLUMNS - set(dataframe.columns)

        if missing_columns:
            raise ValueError(
                f"{name} is missing required columns: "
                f"{sorted(missing_columns)}"
            )

    if cashflow_statement.empty:
        raise ValueError("Cash flow statement is empty.")
    if income_statement.empty:
        raise ValueError("Income statement is empty.")

    cashflow = cashflow_statement.copy()
    income = income_statement.copy()

    cashflow["value"] = pd.to_numeric(
        cashflow["value"], errors="coerce"
    )

    income["value"] = pd.to_numeric(
        income["value"], errors="coerce"
    )

    results = []

    periods = cashflow["reporting_period"].dropna().unique()

    for period in periods:

        period_cashflow = cashflow[
            cashflow["reporting_period"] == period
        ]

        period_income = income[
            income["reporting_period"] == period
        ]

        ocf_values = period_cashflow.loc[
            period_cashflow["metric"] == "operating_cash_flow",
            "value",
        ].dropna()

        capex_values = period_cashflow.loc[
            period_cashflow["metric"] == "capital_expenditure",
            "value",
        ].dropna()

        income_values = period_income.loc[
            period_income["metric"] == "net_income",
            "value",
        ].dropna()

        operating_cash_flow = (
            ocf_values.iloc[0] if not ocf_values.empty else float("nan")
        )

        capital_expenditure = (
            abs(capex_values.iloc[0])
            if not capex_values.empty
            else float("nan")
        )

        net_income = (
            income_values.iloc[0]
            if not income_values.empty
            else float("nan")
        )

        if pd.notna(operating_cash_flow) and pd.notna(capital_expenditure):
            free_cash_flow = operating_cash_flow - capital_expenditure
        else:
            free_cash_flow = float("nan")

        if (
            pd.notna(operating_cash_flow)
            and pd.notna(net_income)
            and net_income > 0
        ):
            cash_conversion_ratio = operating_cash_flow / net_income
        else:
            cash_conversion_ratio = float("nan")

        if pd.isna(operating_cash_flow) or pd.isna(net_income):
            assessment = "Insufficient Data"
        elif operating_cash_flow < net_income:
            assessment = "Operating Cash Flow Below Net Income"
        else:
            assessment = "Operating Cash Flow Meets or Exceeds Net Income"

        results.append({
            "reporting_period": period,
            "operating_cash_flow": operating_cash_flow,
            "capital_expenditure": capital_expenditure,
            "free_cash_flow": free_cash_flow,
            "net_income": net_income,
            "cash_conversion_ratio": cash_conversion_ratio,
            "cash_flow_assessment": assessment,
        })

    return pd.DataFrame(results)
