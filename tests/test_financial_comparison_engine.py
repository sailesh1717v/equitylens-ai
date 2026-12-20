import unittest
from analysis.financial_comparison_engine import compare_companies

class TestFinancialComparisonEngine(unittest.TestCase):

    def setUp(self):
        self.companies = [
            {
                "company_information": {
                    "name": "Infosys",
                    "symbol": "INFY.NS",
                },
                "financial_performance": {
                    "revenue_growth": 12.5,
                    "profit_growth": 10.2,
                    "profitability": 85,
                    "financial_health": 90,
                    "financial_score": 86,
                },
            },
            {
                "company_information": {
                    "name": "TCS",
                    "symbol": "TCS.NS",
                },
                "financial_performance": {
                    "revenue_growth": 15.0,
                    "profit_growth": 13.0,
                    "profitability": 88,
                    "financial_health": 92,
                    "financial_score": 91,
                },
            },
        ]

    def test_compares_multiple_companies(self):
        result = compare_companies(self.companies)

        self.assertEqual(result["companies_compared"], 2)
        self.assertEqual(len(result["comparison_results"]), 2)

    def test_ranks_by_financial_score(self):
        result = compare_companies(self.companies)

        ranked = result["comparison_results"]

        self.assertEqual(ranked[0]["company_name"], "TCS")
        self.assertEqual(ranked[1]["company_name"], "Infosys")

    def test_preserves_financial_metrics(self):
        result = compare_companies(self.companies)

        infosys = result["comparison_results"][1]

        self.assertEqual(infosys["revenue_growth"], 12.5)
        self.assertEqual(infosys["profit_growth"], 10.2)
        self.assertEqual(infosys["financial_score"], 86)

    def test_handles_missing_financial_score(self):
        companies = [
            {
                "company_information": {"name": "Company A"},
                "financial_performance": {},
            }
        ]

        result = compare_companies(companies)

        self.assertEqual(result["companies_compared"], 1)
        self.assertIsNone(
            result["comparison_results"][0]["financial_score"]
        )

    def test_empty_company_list(self):
        result = compare_companies([])

        self.assertEqual(result["companies_compared"], 0)
        self.assertEqual(result["comparison_results"], [])

    def test_invalid_input_raises_error(self):
        with self.assertRaises(TypeError):
            compare_companies("Infosys")

    def test_skips_invalid_profiles(self):
        result = compare_companies([None, "invalid"])

        self.assertEqual(result["companies_compared"], 0)


if __name__ == "__main__":
    unittest.main()
