import unittest
from unittest.mock import patch
from intelligence.quarterly_results_collector import collect_quarterly_results

class TestQuarterlyResultsCollector(unittest.TestCase):

    @patch("intelligence.quarterly_results_collector.fetch_company_financial_data")
    @patch("intelligence.quarterly_results_collector.load_watchlist")
    def test_collect_success(self, mock_watchlist, mock_fetch):
        mock_watchlist.return_value = ["INFY"]
        mock_fetch.return_value = {
            "financial_statements": {
                "income": {},
                "balance": {},
                "cashflow": {},
            }
        }

        results = collect_quarterly_results()

        self.assertEqual(results["INFY"]["status"], "success")

    @patch("intelligence.quarterly_results_collector.fetch_company_financial_data")
    @patch("intelligence.quarterly_results_collector.load_watchlist")
    def test_collect_failure(self, mock_watchlist, mock_fetch):
        mock_watchlist.return_value = ["INFY"]
        mock_fetch.side_effect = RuntimeError("API error")

        results = collect_quarterly_results()

        self.assertEqual(results["INFY"]["status"], "failed")

    @patch("intelligence.quarterly_results_collector.load_watchlist")
    def test_empty_watchlist(self, mock_watchlist):
        mock_watchlist.return_value = []

        results = collect_quarterly_results()

        self.assertEqual(results, {})


if __name__ == "__main__":
    unittest.main()