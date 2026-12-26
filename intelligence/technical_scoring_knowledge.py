TECHNICAL_SCORING_RULES = """
EquityLens AI Technical Market Score is calculated out of 100.

Trend conditions:
- Close above EMA-20: +10 points
- EMA-20 above EMA-50: +10 points
- Close above EMA-20 and EMA-20 above EMA-50: +10 points

RSI-14 conditions:
- RSI between 50 and 65 inclusive: +25
- RSI between 45 and 50 (excluding 50), or above 65 up to 70 inclusive: +15
- RSI between 40 and 45 (excluding 45): +5
- Other RSI values: +0

Volume ratio conditions:
- Volume ratio >= 2: +25
- Volume ratio >= 1.5: +20
- Volume ratio >= 1.2: +10
- Volume ratio >= 1: +5
- Below 1: +0

Daily percentage change conditions:
- Change >= 2%: +20
- Change >= 1% and below 2%: +15
- Change > 0% and below 1%: +10
- Change >= -1% and <= 0%: +5
- Below -1%: +0

The final score is the sum of all applicable points, capped at 100.
If get_numeric_values(stock) returns None, the score is None.

Important:
The scoring conditions are independent. Multiple trend conditions can award points simultaneously.
This is the actual implementation logic, not a generalized technical analysis model.
"""