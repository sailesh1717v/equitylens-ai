import unittest
from intelligence.competitive_intelligence_report import generate_competitive_intelligence_report

class TestCompetitiveIntelligenceReport(unittest.TestCase):

    def setUp(self):
        self.target = {
            "company_information": {
                "name": "Infosys",
                "symbol": "INFY.NS",
                "sector": "Technology",
                "industry": "IT Services",
            }
        }
        self.competitors = [
            {
                "company_information": {
                    "name": "TCS",
                    "symbol": "TCS.NS",
                }
            },
            {
                "company_information": {
                    "name": "Wipro",
                    "symbol": "WIPRO.NS",
                }
            },
        ]
        self.financial_comparison = {
            "comparison_results": [
                {"company_name": "TCS", "financial_score": 91},
                {"company_name": "Infosys", "financial_score": 86},
            ]
        }
        self.business_comparison = {
            "business_comparison": [
                {"company_name": "TCS", "business_overview": "IT Services"},
                {"company_name": "Infosys", "business_overview": "Consulting"},
            ]
        }

    def test_generates_report(self):
        result = generate_competitive_intelligence_report(
            self.target,
            self.competitors,
            self.financial_comparison,
            self.business_comparison,
        )
        self.assertEqual(
            result["report_title"],
            "Competitive Intelligence Report",
        )

    def test_preserves_target_company(self):
        result = generate_competitive_intelligence_report(
            self.target,
            self.competitors,
            self.financial_comparison,
            self.business_comparison,
        )
        self.assertEqual(
            result["target_company"]["name"],
            "Infosys",
        )

    def test_includes_competitors(self):
        result = generate_competitive_intelligence_report(
            self.target,
            self.competitors,
            self.financial_comparison,
            self.business_comparison,
        )
        self.assertEqual(len(result["competitors"]), 2)
        self.assertEqual(result["competitors"][0]["name"], "TCS")

    def test_includes_financial_comparison(self):
        result = generate_competitive_intelligence_report(
            self.target,
            self.competitors,
            self.financial_comparison,
            self.business_comparison,
        )
        self.assertEqual(
            result["financial_comparison"][0]["financial_score"],
            91,
        )

    def test_includes_business_comparison(self):
        result = generate_competitive_intelligence_report(
            self.target,
            self.competitors,
            self.financial_comparison,
            self.business_comparison,
        )
        self.assertEqual(
            result["business_comparison"][0]["business_overview"],
            "IT Services",
        )

    def test_includes_disclaimer(self):
        result = generate_competitive_intelligence_report(
            self.target,
            self.competitors,
            self.financial_comparison,
            self.business_comparison,
        )
        self.assertIn("research purposes", result["disclaimer"])

    def test_reports_company_count(self):
        result = generate_competitive_intelligence_report(
            self.target,
            self.competitors,
            self.financial_comparison,
            self.business_comparison,
        )
        self.assertEqual(
            result["report_metadata"]["companies_compared"],
            2,
        )

if __name__ == "__main__":
    unittest.main()
