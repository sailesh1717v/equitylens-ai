from market_data.market_data_client import fetch_company_profile,fetch_financial_statements

symbol = "INFY.NS"
print("COMPANY PROFILE")
profile = fetch_company_profile(symbol)
for key, value in profile.items():
    print(f"{key}: {value}")

print("\nANNUAL INCOME STATEMENT")
income = fetch_financial_statements(
    symbol,
    statement="income",
    frequency="annual"
)
print(income.iloc[:, :2])

print("\nQUARTERLY INCOME STATEMENT")
quarterly_income = fetch_financial_statements(
    symbol,
    statement="income",
    frequency="quarterly"
)
print(quarterly_income.iloc[:, :2])

print("\nANNUAL BALANCE SHEET")
balance_sheet = fetch_financial_statements(
    symbol,
    statement="balance",
    frequency="annual"
)
print(balance_sheet.iloc[:, :2])

print("\nANNUAL CASH FLOW STATEMENT")
cashflow = fetch_financial_statements(
    symbol,
    statement="cashflow",
    frequency="annual"
)
print(cashflow.iloc[:, :2])

print("\nQUARTERLY BALANCE SHEET")
quarterly_balance = fetch_financial_statements(
    symbol,
    statement="balance",
    frequency="quarterly"
)
print(quarterly_balance.iloc[:, :2])

print("\nQUARTERLY CASH FLOW")
quarterly_cashflow = fetch_financial_statements(
    symbol,
    statement="cashflow",
    frequency="quarterly"
)
print(quarterly_cashflow.iloc[:, :2])
