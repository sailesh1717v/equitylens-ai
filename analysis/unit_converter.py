import pandas as pd

CURRENCY_DIVISORS = {
    "INR": 10_000_000,  # INR to crore
    "USD": 1_000_000,   # USD to million
}

def convert_to_display_units(data):
    """
    Add a converted value column while preserving original values.

    INR is converted to crore.
    USD is converted to million.
    Other currencies remain in their original units.
    """

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Financial data must be a pandas DataFrame.")

    required_columns = {"value", "currency"}

    missing_columns = required_columns - set(data.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    result = data.copy()

    result["display_value"] = pd.to_numeric(
        result["value"],
        errors="coerce"
    )

    result["display_unit"] = "currency_units"

    for currency, divisor in CURRENCY_DIVISORS.items():
        mask = result["currency"].eq(currency)

        result.loc[mask, "display_value"] = (
            result.loc[mask, "display_value"] / divisor
        )

        result.loc[mask, "display_unit"] = (
            "crore" if currency == "INR" else "million"
        )

    return result
