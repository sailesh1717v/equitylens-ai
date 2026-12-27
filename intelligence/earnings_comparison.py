import pandas as pd

def compare_quarterly_values(current, previous):
    if current is None or previous is None:
        return None

    try:
        current = float(current)
        previous = float(previous)
    except (TypeError, ValueError):
        return None

    if pd.isna(current) or pd.isna(previous) or previous == 0:
        return None

    return {
        "current": current,
        "previous": previous,
        "change": current - previous,
        "growth_percent": ((current - previous) / abs(previous)) * 100,
    }

def compare_quarterly_statements(current, previous):
    comparison = {}

    for statement_type in ("income", "balance", "cashflow"):
        current_statement = current.get(statement_type)
        previous_statement = previous.get(statement_type)

        statement_comparison = {}

        if not isinstance(current_statement, pd.DataFrame):
            comparison[statement_type] = statement_comparison
            continue
        if not isinstance(previous_statement, pd.DataFrame):
            comparison[statement_type] = statement_comparison
            continue

        required_columns = {"metric", "reporting_period", "value"}

        if not required_columns.issubset(current_statement.columns):
            comparison[statement_type] = statement_comparison
            continue
        if not required_columns.issubset(previous_statement.columns):
            comparison[statement_type] = statement_comparison
            continue
        if current_statement.empty or previous_statement.empty:
            comparison[statement_type] = statement_comparison
            continue

        current_period = current_statement["reporting_period"].max()
        previous_period = previous_statement["reporting_period"].max()

        current_data = current_statement[
            current_statement["reporting_period"] == current_period
        ]

        previous_data = previous_statement[
            previous_statement["reporting_period"] == previous_period
        ]

        for metric in current_data["metric"].unique():
            current_value = current_data.loc[
                current_data["metric"] == metric, "value"
            ].iloc[0]

            previous_values = previous_data.loc[
                previous_data["metric"] == metric, "value"
            ]
            if previous_values.empty:
                continue

            statement_comparison[metric] = compare_quarterly_values(
                current_value,
                previous_values.iloc[0],
            )

        comparison[statement_type] = statement_comparison

    return comparison