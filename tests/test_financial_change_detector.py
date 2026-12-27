import unittest
from intelligence.financial_change_detector import detect_financial_changes

class TestFinancialChangeDetector(unittest.TestCase):

    def test_revenue_decline_alert(self):
        comparison = {
            "income": {
                "revenue": {
                    "growth_percent": -15,
                    "current": 85,
                    "previous": 100,
                }
            }
        }

        alerts = detect_financial_changes(comparison)

        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["metric"], "revenue")

    def test_profit_decline_alert(self):
        comparison = {
            "income": {
                "net_income": {
                    "growth_percent": -20,
                    "current": 80,
                    "previous": 100,
                }
            }
        }

        alerts = detect_financial_changes(comparison)

        self.assertEqual(len(alerts), 1)

    def test_no_alert_for_small_change(self):
        comparison = {
            "income": {
                "revenue": {
                    "growth_percent": -5,
                    "current": 95,
                    "previous": 100,
                }
            }
        }

        alerts = detect_financial_changes(comparison)

        self.assertEqual(alerts, [])

    def test_empty_comparison(self):
        alerts = detect_financial_changes({})
        self.assertEqual(alerts, [])


if __name__ == "__main__":
    unittest.main()