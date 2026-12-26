import unittest
from ipo_intelligence.ipo_financial_extractor import extract_field_value

class TestIPOFinancialExtractor(unittest.TestCase):

    def test_revenue_from_operations(self):
        text = "Revenue from operations 44,490 40,986 86,769 80,300"
        self.assertEqual(
            extract_field_value(text, [r"revenue\s+from\s+operations"]),
            44490
        )

    def test_net_profit(self):
        text = "Net profit (after non-controlling interests) 7,364 6,506 14,285 12,874"
        self.assertEqual(
            extract_field_value(text, [r"net\s+profit"]),
            7364
        )

    def test_total_assets(self):
        text = "Total assets 1,60,380 1,48,903"
        self.assertEqual(
            extract_field_value(text, [r"total\s+assets"]),
            160380
        )

    def test_missing_value(self):
        text = "Trade receivables 33,968 31,158"
        self.assertIsNone(
            extract_field_value(text, [r"revenue\s+from\s+operations"])
        )

    def test_ratio_page_not_used_as_revenue(self):
        text = "Profit after tax (PAT) / revenue 16.6% 15.9%"
        self.assertIsNone(
            extract_field_value(text, [r"revenue\s+from\s+operations"])
        )

    def test_infosys_statement_values(self):
        text = """
        Statement of comprehensive income
        Revenues
        44,490 40,986 86,769 80,300
        Net profit (after non-controlling interests)
        7,364 6,506 14,285 12,874
        Balance sheet data
        Total assets
        1,60,380 1,48,903
        Total liabilites
        56,636 52,700
        """

        self.assertEqual(
            extract_field_value(text, [r"revenues?"]),
            44490
        )

        self.assertEqual(
            extract_field_value(text, [r"net\s+profit\s*\(after\s+non.controlling\s+interests\)"]),
            7364
        )

        self.assertEqual(
            extract_field_value(text, [r"total\s+assets"]),
            160380
        )

        self.assertEqual(
            extract_field_value(text, [r"total\s+liabilites"]),
            56636
        )


if __name__ == "__main__":
    unittest.main()
