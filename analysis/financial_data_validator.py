import pandas as pd

REQUIRED_COLUMNS = {
    "metric",
    "original_metric",
    "reporting_period",
    "value",
    "currency",
    "unit",
    "statement_type",
    "frequency",
    "source",
}

def validate_financial_data(data):
    """
    Validate a normalized financial DataFrame.

    Returns a report containing validation status,
    errors and warnings.
    """

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Financial data must be a pandas DataFrame.")

    errors = []
    warnings = []

    if data.empty:
        raise ValueError("Financial data cannot be empty.")

    missing_columns = REQUIRED_COLUMNS - set(data.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    if data["metric"].isna().any():
        errors.append("Metric contains missing values.")

    if data["reporting_period"].isna().any():
        errors.append("Reporting period contains missing values.")

    if data["currency"].isna().any():
        warnings.append("Some records have missing currency information.")

    if data["value"].isna().any():
        warnings.append("Some financial values are missing or non-numeric.")

    numeric_values = pd.to_numeric(data["value"], errors="coerce")

    invalid_numeric_values = (
        data["value"].notna() & numeric_values.isna()
    )

    if invalid_numeric_values.any():
        errors.append("Financial values must be numeric.")

    if data["reporting_period"].dtype == "object":
        try:
            pd.to_datetime(data["reporting_period"], errors="raise")
        except (ValueError, TypeError):
            errors.append("Reporting periods contain invalid dates.")

    valid_statement_types = {"income", "balance", "cashflow"}

    invalid_statements = (
        set(data["statement_type"].dropna())
        - valid_statement_types
    )

    if invalid_statements:
        errors.append(
            f"Invalid statement types: {sorted(invalid_statements)}"
        )

    valid_frequencies = {"annual", "quarterly"}

    invalid_frequencies = (
        set(data["frequency"].dropna())
        - valid_frequencies
    )

    if invalid_frequencies:
        errors.append(
            f"Invalid reporting frequencies: {sorted(invalid_frequencies)}"
        )

    duplicate_columns = ["metric", "reporting_period", "statement_type"]

    duplicates = data.duplicated(
        subset=duplicate_columns,
        keep=False
    )

    if duplicates.any():
        warnings.append(
            f"Found {int(duplicates.sum())} potentially duplicate records."
        )

    return {
        "is_valid": len(errors) == 0,
        "total_records": len(data),
        "errors": errors,
        "warnings": warnings,
    }
