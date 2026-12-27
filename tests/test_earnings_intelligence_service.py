import unittest
from unittest.mock import patch
from intelligence.earnings_intelligence_service import generate_earnings_intelligence

class TestEarningsIntelligenceService(unittest.TestCase):

    @patch("intelligence.earnings_intelligence_service.load_quarterly_results")
    def test_empty_results(self, mock_load):
        mock_load.return_value = {}

        result = generate_earnings_intelligence()

        self.assertEqual(result, {})

    @patch("intelligence.earnings_intelligence_service.load_quarterly_results")
    def test_failed_company(self, mock_load):
        mock_load.return_value = {
            "INFY": {
                "status": "failed",
                "error": "API error",
            }
        }

        result = generate_earnings_intelligence()

        self.assertEqual(result["INFY"]["status"], "failed")


if __name__ == "__main__":
    unittest.main()