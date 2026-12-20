import unittest
from intelligence.competitor_data_model import build_competitor_profile

class TestCompetitorDataModel(unittest.TestCase):

    def test_build_profile_with_data(self):
        financial_analysis = {
            "company_information": {
                "symbol": "INFY.NS",
                "sector": "Technology",
                "industry": "IT Services",
            },
            "financial_performance": {
                "financial_score": 86,
                "revenue_growth": 12.5,
            },
        }

        business_intelligence = {
            "business_overview": "IT consulting company",
            "products_services": ["Consulting", "Software"],
            "business_segments": ["IT Services"],
            "competitive_advantages": ["Strong client base"],
            "business_risks": ["Competition"],
            "revenue_sources": ["IT consulting"],
            "sources": ["Annual Report FY2025"],
        }

        result = build_competitor_profile(
            "Infosys",
            financial_analysis,
            business_intelligence,
        )

        self.assertEqual(result["company_information"]["name"], "Infosys")
        self.assertEqual(result["company_information"]["symbol"], "INFY.NS")
        self.assertEqual(result["financial_performance"]["financial_score"], 86)
        self.assertEqual(
            result["business_intelligence"]["business_overview"],
            "IT consulting company",
        )
        self.assertEqual(result["sources"], ["Annual Report FY2025"])

    def test_build_profile_without_optional_data(self):
        result = build_competitor_profile("TCS")

        self.assertEqual(result["company_information"]["name"], "TCS")
        self.assertEqual(result["financial_performance"], {})
        self.assertEqual(
            result["business_intelligence"]["products_services"],
            [],
        )

    def test_empty_company_name_raises_error(self):
        with self.assertRaises(ValueError):
            build_competitor_profile(" ")

    def test_invalid_financial_data_raises_error(self):
        with self.assertRaises(TypeError):
            build_competitor_profile("Infosys", financial_analysis=[])

    def test_invalid_business_data_raises_error(self):
        with self.assertRaises(TypeError):
            build_competitor_profile("Infosys", business_intelligence=[])


if __name__ == "__main__":
    unittest.main()
