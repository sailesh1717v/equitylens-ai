import unittest
from unittest.mock import patch
from intelligence.company_comparison_service import research_comparison_company,compare_company_group
class TestCompanyComparisonService(unittest.TestCase):

    def setUp(self):
        self.sample_data = {
            "profile": {
                "name": "Infosys",
                "symbol": "INFY.NS",
            },
            "financial_score": {
                "overall_score": 86,
                "data_coverage_pct": 90,
                "category_scores": {"profitability": 85},
                "strengths": ["Profitability"],
                "weaknesses": ["Growth"],
            },
        }
        self.sample_company_profile = {
            "company_information": {
                "name": "Infosys",
                "symbol": "INFY.NS",
                "sector": "Technology",
                "industry": "IT Services",
            }
        }
        self.sample_business_result = {
            "status": "success",
            "business_intelligence": {
                "business_overview": "IT consulting company",
                "products_services": ["Consulting"],
                "business_segments": ["IT Services"],
                "competitive_advantages": ["Global delivery"],
                "business_risks": ["Competition"],
                "revenue_sources": ["Consulting"],
                "sources": ["Annual Report"],
            },
        }
        self.sample_competitor_profile = {
            "company_information": {
                "name": "Infosys",
                "symbol": "INFY.NS",
                "sector": "Technology",
                "industry": "IT Services",
            },
            "financial_performance": {
                "financial_score": 86,
            },
            "business_intelligence": {
                "business_overview": "IT consulting company",
            },
            "sources": [],
        }

    @patch(
        "intelligence.company_comparison_service.build_competitor_profile"
    )
    @patch(
        "intelligence.company_comparison_service.research_company_business"
    )
    @patch(
        "intelligence.company_comparison_service.build_company_profile"
    )
    @patch(
        "intelligence.company_comparison_service.process_financial_data"
    )
    @patch(
        "intelligence.company_comparison_service.fetch_company_financial_data"
    )
    def test_research_comparison_company(
        self,
        mock_fetch,
        mock_process,
        mock_build_profile,
        mock_business,
        mock_competitor,
    ):
        mock_fetch.return_value = self.sample_data
        mock_process.return_value = self.sample_data
        mock_build_profile.return_value = self.sample_company_profile
        mock_business.return_value = self.sample_business_result
        mock_competitor.return_value = self.sample_competitor_profile

        result = research_comparison_company("INFY.NS")

        mock_fetch.assert_called_once()
        mock_process.assert_called_once()
        mock_build_profile.assert_called_once()
        mock_business.assert_called_once()
        mock_competitor.assert_called_once()

        self.assertEqual(
            result["company_information"]["name"],
            "Infosys",
        )

    @patch(
        "intelligence.company_comparison_service.build_competitor_profile"
    )
    @patch(
        "intelligence.company_comparison_service.research_company_business"
    )
    @patch(
        "intelligence.company_comparison_service.build_company_profile"
    )
    @patch(
        "intelligence.company_comparison_service.process_financial_data"
    )
    @patch(
        "intelligence.company_comparison_service.fetch_company_financial_data"
    )
    def test_handles_missing_business_evidence(
        self,
        mock_fetch,
        mock_process,
        mock_build_profile,
        mock_business,
        mock_competitor,
    ):
        mock_fetch.return_value = self.sample_data
        mock_process.return_value = self.sample_data
        mock_build_profile.return_value = self.sample_company_profile

        mock_business.return_value = {
            "status": "insufficient_evidence",
            "business_intelligence": None,
        }

        mock_competitor.return_value = self.sample_competitor_profile

        result = research_comparison_company("INFY.NS")

        mock_competitor.assert_called_once()

        self.assertEqual(
            result["company_information"]["name"],
            "Infosys",
        )

    @patch(
        "intelligence.company_comparison_service.generate_competitive_intelligence_report"
    )
    @patch(
        "intelligence.company_comparison_service.compare_businesses"
    )
    @patch(
        "intelligence.company_comparison_service.compare_companies"
    )
    @patch(
        "intelligence.company_comparison_service.identify_competitors"
    )
    @patch(
        "intelligence.company_comparison_service.research_comparison_company"
    )
    def test_compare_company_group(
        self,
        mock_research,
        mock_identify,
        mock_financial,
        mock_business,
        mock_report,
    ):
        mock_research.return_value = self.sample_competitor_profile

        mock_identify.return_value = [
            {
                "company_profile": self.sample_competitor_profile,
            }
        ]

        mock_financial.return_value = {
            "comparison_results": [],
        }

        mock_business.return_value = {
            "business_comparison": [],
        }

        mock_report.return_value = {
            "report_title": "Competitive Intelligence Report",
        }

        result = compare_company_group(
            "INFY.NS",
            ["TCS.NS"],
        )

        self.assertEqual(
            result["report_title"],
            "Competitive Intelligence Report",
        )

        self.assertEqual(mock_research.call_count, 2)
        mock_identify.assert_called_once()
        mock_financial.assert_called_once()
        mock_business.assert_called_once()
        mock_report.assert_called_once()


if __name__ == "__main__":
    unittest.main()
