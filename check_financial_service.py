from market_data.financial_data_service import (
    fetch_company_financial_data,
)

data = fetch_company_financial_data(
    "INFY.NS",
    frequency="annual",
    historical_period="1y",
)

print("\nCOMPANY PROFILE")
print(data["profile"])

print("\nHISTORICAL STOCK DATA")
print(data["historical_data"].tail())

for statement_type, statement in data["financial_statements"].items():
    print(f"\n{statement_type.upper()} STATEMENT")
    print(statement.head(10))

print("\nINTEGRATION TEST COMPLETED")
