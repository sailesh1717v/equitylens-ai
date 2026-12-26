import unittest
from ipo_intelligence.ipo_data_extractor import extract_ipo_data


class TestIPODataExtractor(unittest.TestCase):

    def test_extract_financial_values(self):
        results = [{
            "title": "Company Financial Report",
            "content": "Revenue from operations 800 crore. Profit after tax 120 crore. Total borrowings 200 crore. Total assets 1000 crore.",
            "url": "https://example.com/report",
        }]

        data = extract_ipo_data(results, "Company Financial Report")

        self.assertEqual(data["revenue"], 800)
        self.assertEqual(data["profit"], 120)
        self.assertEqual(data["debt"], 200)
        self.assertEqual(data["total_assets"], 1000)

    def test_missing_values_remain_none(self):
        results = [{
            "title": "IPO Overview",
            "content": "The company plans to launch an IPO.",
            "url": "https://example.com/ipo",
        }]

        data = extract_ipo_data(results, "IPO Overview")

        self.assertIsNone(data["revenue"])
        self.assertIsNone(data["profit"])
        self.assertIsNone(data["debt"])
        self.assertIsNone(data["total_assets"])

    def test_extract_issue_size(self):
        results = [{
            "title": "IPO Details",
            "content": "Total issue size is Rs 3000 crore.",
            "url": "https://example.com/ipo",
        }]

        data = extract_ipo_data(results, "IPO Details")

        self.assertEqual(data["issue_size"], 3000)


if __name__ == "__main__":
    unittest.main()