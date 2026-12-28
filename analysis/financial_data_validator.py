import pandas as pd
import numpy as np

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

VALID_STATEMENT_TYPES = {"income", "balance", "cashflow"}
VALID_FREQUENCIES = {"annual", "quarterly"}

def validate_financial_data(data):
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Financial data must be a pandas DataFrame.")

    if data.empty:
        raise ValueError("Financial data cannot be empty.")

    missing_columns = REQUIRED_COLUMNS - set(data.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    errors = []
    warnings = []

    if data["metric"].isna().any():
        errors.append("Metric contains missing values.")

    if data["metric"].fillna("").astype(str).str.strip().eq("").any():
        errors.append("Metric contains empty names.")

    if data["reporting_period"].isna().any():
        errors.append("Reporting period contains missing values.")

    try:
        periods = pd.to_datetime(data["reporting_period"], errors="raise")
        if periods.isna().any():
            errors.append("Reporting periods contain missing dates.")
    except (ValueError, TypeError):
        errors.append("Reporting periods contain invalid dates.")

    if data["currency"].isna().any():
        warnings.append("Some records have missing currency information.")

    if data["unit"].isna().any():
        warnings.append("Some records have missing unit information.")

    if data["value"].isna().any():
        warnings.append("Some financial values are missing or non-numeric.")

    numeric_values = pd.to_numeric(data["value"], errors="coerce")

    invalid_numeric_values = data["value"].notna() & numeric_values.isna()

    if invalid_numeric_values.any():
        errors.append("Financial values must be numeric.")

    if np.isinf(numeric_values.dropna()).any():
        errors.append("Financial values cannot be infinite.")

    if data["currency"].fillna("").astype(str).str.strip().eq("").any():
        warnings.append("Some records have empty currency information.")

    if data["unit"].fillna("").astype(str).str.strip().eq("").any():
        warnings.append("Some records have empty unit information.")

    invalid_statements = (
        set(data["statement_type"].dropna()) - VALID_STATEMENT_TYPES
    )

    if invalid_statements:
        errors.append(
            f"Invalid statement types: {sorted(invalid_statements)}"
        )

    invalid_frequencies = (
        set(data["frequency"].dropna()) - VALID_FREQUENCIES
    )

    if invalid_frequencies:
        errors.append(
            f"Invalid reporting frequencies: {sorted(invalid_frequencies)}"
        )

    duplicate_columns = ["metric", "reporting_period", "statement_type"]

    duplicates = data.duplicated(subset=duplicate_columns, keep=False)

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
