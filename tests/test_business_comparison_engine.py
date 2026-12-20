import unittest
from intelligence.business_comparison_engine import compare_businesses

class TestBusinessComparisonEngine(unittest.TestCase):

    def setUp(self):
        self.companies = [
            {
                "company_information": {
                    "name": "Infosys",
                    "symbol": "INFY.NS",
                },
                "business_intelligence": {
                    "business_overview": "IT consulting and services",
                    "products_services": ["Consulting", "Software"],
                    "business_segments": ["IT Services"],
                    "competitive_advantages": ["Global delivery network"],
                    "business_risks": ["Technology competition"],
                    "revenue_sources": ["Consulting services"],
                },
                "sources": ["Infosys Annual Report FY2025"],
            },
            {
                "company_information": {
                    "name": "TCS",
                    "symbol": "TCS.NS",
                },
                "business_intelligence": {
                    "business_overview": "IT and digital services",
                    "products_services": ["Cloud", "Consulting"],
                    "business_segments": ["IT Services"],
                    "competitive_advantages": ["Large client base"],
                    "business_risks": ["Global market risks"],
                    "revenue_sources": ["IT contracts"],
                },
                "sources": ["TCS Annual Report FY2025"],
            },
        ]

    def test_compares_multiple_companies(self):
        result = compare_businesses(self.companies)

        self.assertEqual(result["companies_compared"], 2)
        self.assertEqual(len(result["business_comparison"]), 2)

    def test_preserves_business_overview(self):
        result = compare_businesses(self.companies)

        infosys = result["business_comparison"][0]

        self.assertEqual(
            infosys["business_overview"],
            "IT consulting and services",
        )

    def test_preserves_products_and_services(self):
        result = compare_businesses(self.companies)

        infosys = result["business_comparison"][0]

        self.assertEqual(
            infosys["products_services"],
            ["Consulting", "Software"],
        )

    def test_preserves_competitive_advantages(self):
        result = compare_businesses(self.companies)

        infosys = result["business_comparison"][0]

        self.assertEqual(
            infosys["competitive_advantages"],
            ["Global delivery network"],
        )

    def test_preserves_sources(self):
        result = compare_businesses(self.companies)

        infosys = result["business_comparison"][0]

        self.assertEqual(
            infosys["sources"],
            ["Infosys Annual Report FY2025"],
        )

    def test_empty_company_list(self):
        result = compare_businesses([])

        self.assertEqual(result["companies_compared"], 0)
        self.assertEqual(result["business_comparison"], [])

    def test_invalid_input_raises_error(self):
        with self.assertRaises(TypeError):
            compare_businesses("Infosys")


if __name__ == "__main__":
    unittest.main()
