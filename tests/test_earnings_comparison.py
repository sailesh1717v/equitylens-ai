import unittest
from intelligence.earnings_comparison import compare_quarterly_values,compare_quarterly_statements

class TestEarningsComparison(unittest.TestCase):

    def test_growth(self):
        result = compare_quarterly_values(120, 100)
        self.assertEqual(result["growth_percent"], 20)

    def test_decline(self):
        result = compare_quarterly_values(80, 100)
        self.assertEqual(result["growth_percent"], -20)

    def test_zero_previous(self):
        result = compare_quarterly_values(100, 0)
        self.assertIsNone(result)

    def test_invalid_values(self):
        result = compare_quarterly_values("abc", 100)
        self.assertIsNone(result)

    def test_statement_comparison(self):
        import pandas as pd

        current = {
            "income": pd.DataFrame({
                "metric": ["revenue"],
                "reporting_period": [pd.Timestamp("2026-09-30")],
                "value": [120],
            }),
            "balance": pd.DataFrame(),
            "cashflow": pd.DataFrame(),
        }

        previous = {
            "income": pd.DataFrame({
                "metric": ["revenue"],
                "reporting_period": [pd.Timestamp("2026-06-30")],
                "value": [100],
            }),
            "balance": pd.DataFrame(),
            "cashflow": pd.DataFrame(),
        }

        result = compare_quarterly_statements(current, previous)

        self.assertEqual(
            result["income"]["revenue"]["growth_percent"],
            20,
        )


if __name__ == "__main__":
    unittest.main()