import pandas as pd


METRIC_MAPPING = {
    "Operating Revenue": "revenue",
    "Total Revenue": "revenue",
    "Gross Profit": "gross_profit",
    "Operating Income": "operating_income",
    "Operating Expense": "operating_expenses",
    "Cost Of Revenue": "cost_of_revenue",
    "Total Expenses": "total_expenses",
    "EBIT": "ebit",
    "Normalized EBITDA": "ebitda",
    "Net Income": "net_income",
    "Net Income Common Stockholders": "net_income_common_stockholders",
    "Pretax Income": "pretax_income",
    "Tax Provision": "tax_provision",
    "Interest Expense": "interest_expense",
    "Interest Income": "interest_income",
    "Reconciled Depreciation": "depreciation",

    "Total Assets": "total_assets",
    "Total Liabilities Net Minority Interest": "total_liabilities",
    "Stockholders Equity": "shareholders_equity",
    "Common Stock Equity": "common_stock_equity",
    "Total Debt": "total_debt",
    "Working Capital": "working_capital",
    "Current Assets": "current_assets",
    "Current Liabilities": "current_liabilities",
    "Total Non Current Assets": "non_current_assets",
    "Total Non Current Liabilities Net Minority Interest": "non_current_liabilities",
    "Cash And Cash Equivalents": "cash_and_equivalents",
    "Cash Cash Equivalents And Short Term Investments": "cash_and_short_term_investments",
    "Accounts Receivable": "accounts_receivable",
    "Accounts Payable": "accounts_payable",
    "Inventory": "inventory",
    "Retained Earnings": "retained_earnings",
    "Invested Capital": "invested_capital",
    "Tangible Book Value": "tangible_book_value",
    "Net PPE": "net_ppe",
    "Goodwill": "goodwill",

    "Operating Cash Flow": "operating_cash_flow",
    "Investing Cash Flow": "investing_cash_flow",
    "Financing Cash Flow": "financing_cash_flow",
    "Capital Expenditure": "capital_expenditure",
    "Free Cash Flow": "free_cash_flow",
    "Depreciation And Amortization": "depreciation_and_amortization",
    "Stock Based Compensation": "stock_based_compensation",
    "Cash Dividends Paid": "cash_dividends_paid",
    "Beginning Cash Position": "beginning_cash_position",
    "End Cash Position": "ending_cash_position",
    "Changes In Cash": "changes_in_cash",
    "Change In Working Capital": "change_in_working_capital",
    "Repayment Of Debt": "debt_repayment",
    "Net Long Term Debt Issuance": "net_long_term_debt_issuance",
}


def normalize_financial_statement(statement,currency=None,statement_type="unknown",frequency="unknown",source="Yahoo Finance"):
    """
    Convert a Yahoo Finance financial statement into
    a standardized long-format DataFrame.
    """

    if not isinstance(statement, pd.DataFrame):
        raise TypeError("Statement must be a pandas DataFrame.")
    if statement.empty:
        raise ValueError("Financial statement cannot be empty.")

    records = []

    for raw_metric, values in statement.iterrows():
        normalized_metric = METRIC_MAPPING.get(
            str(raw_metric)
        )

        if normalized_metric is None:
            continue

        for period, value in values.items():
            records.append({
                "metric": normalized_metric,
                "original_metric": str(raw_metric),
                "reporting_period": pd.Timestamp(period),
                "value": value,
                "currency": currency,
                "unit": "currency_units",
                "statement_type": statement_type,
                "frequency": frequency,
                "source": source
            })

    if not records:
        raise ValueError(
            "No recognized financial metrics found."
        )

    result = pd.DataFrame(records)

    result["value"] = pd.to_numeric(
        result["value"],
        errors="coerce"
    )

    return result
