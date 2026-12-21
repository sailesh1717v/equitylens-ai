from market_data.market_data_client import fetch_financial_statements
from market_data.financial_data_normalizer import normalize_financial_statement

for statement_type in ["income", "balance", "cashflow"]:
    print(f"\n{'=' * 50}")
    print(f"NORMALIZED {statement_type.upper()}")
    print("=" * 50)

    raw_data = fetch_financial_statements(
        "INFY.NS",
        statement=statement_type,
        frequency="annual"
    )

    normalized_data = normalize_financial_statement(
        raw_data,
        currency="INR",
        statement_type=statement_type,
        frequency="annual"
    )
    print(normalized_data.head(15))
    print("\nRecognized metrics:")
    print(normalized_data["metric"].unique())
    print("Total records:", len(normalized_data))
