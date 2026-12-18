import pandas as pd

REQUIRED_COLUMNS = {
    "metric",
    "reporting_period",
    "value",
    "frequency",
}
TARGET_METRICS = {"revenue", "net_income"}

def _calculate_percentage_growth(current_value, previous_value):
    """Calculate percentage growth safely."""

    if pd.isna(current_value) or pd.isna(previous_value):
        return None
    if previous_value == 0:
        return None
    return (
        (current_value - previous_value)
        / abs(previous_value)
    ) * 100

def calculate_growth(financial_data):
    """
    Calculate revenue and net profit growth.

    Annual data:
        YoY growth.

    Quarterly data:
        QoQ and YoY growth.

    Uses original financial values, not display-converted values.
    """

    if not isinstance(financial_data, pd.DataFrame):
        raise TypeError("Financial data must be a pandas DataFrame.")
    if financial_data.empty:
        raise ValueError("Financial data cannot be empty.")

    missing_columns = REQUIRED_COLUMNS - set(financial_data.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    data = financial_data.copy()

    data["reporting_period"] = pd.to_datetime(
        data["reporting_period"],
        errors="coerce"
    )

    if data["reporting_period"].isna().any():
        raise ValueError("Invalid reporting periods found.")

    data["value"] = pd.to_numeric(data["value"], errors="coerce")

    data = data.dropna(subset=["value"]).copy()

    if data.empty:
        raise ValueError("No valid financial values available for growth analysis.")

    data = data[data["metric"].isin(TARGET_METRICS)].copy()

    if data.empty:
        raise ValueError("No revenue or net income records found.")

    if not data["frequency"].isin({"annual", "quarterly"}).all():
        raise ValueError("Frequency must be annual or quarterly.")

    if data.duplicated(
        subset=["metric", "reporting_period", "frequency"]
    ).any():
        raise ValueError("Duplicate financial records found.")

    results = []

    for (metric, frequency), group in data.groupby(
        ["metric", "frequency"]
    ):

        group = group.sort_values("reporting_period").copy()

        period_frequency = "Y" if frequency == "annual" else "Q"

        group["period"] = group["reporting_period"].dt.to_period(
            period_frequency
        )

        values_by_period = dict(zip(group["period"], group["value"]))

        for _, row in group.iterrows():

            current_period = row["period"]
            current_value = row["value"]

            if frequency == "annual":
                previous_yoy = values_by_period.get(
                    current_period - 1
                )

                yoy_growth = _calculate_percentage_growth(
                    current_value,
                    previous_yoy
                )

                qoq_growth = None

            else:
                previous_qoq = values_by_period.get(
                    current_period - 1
                )

                previous_yoy = values_by_period.get(
                    current_period - 4
                )

                qoq_growth = _calculate_percentage_growth(
                    current_value,
                    previous_qoq
                )

                yoy_growth = _calculate_percentage_growth(
                    current_value,
                    previous_yoy
                )

            results.append({
                "metric": metric,
                "reporting_period": row["reporting_period"],
                "frequency": frequency,
                "value": current_value,
                "yoy_growth_pct": yoy_growth,
                "qoq_growth_pct": qoq_growth,
            })

    return pd.DataFrame(results).sort_values(
        ["metric", "reporting_period"]
    ).reset_index(drop=True)
