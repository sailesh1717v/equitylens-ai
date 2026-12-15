
import unittest

from ingestion.document_validator import validate_financial_content


class TestFinancialContentValidator(unittest.TestCase):

    def test_valid_financial_report(self):
        pages = [
            {
                "page_number": 1,
                "text": "Financial year FY2025. Revenue and net profit increased."
            },
            {
                "page_number": 2,
                "text": "Balance sheet and cash flow statements."
            }
        ]

        result = validate_financial_content(pages)

        self.assertEqual(result["status"], "accepted")

    def test_valid_ratio_analysis(self):
        pages = [
            {
                "page_number": 1,
                "text": "Ratio Analysis. Financial performance and ROE."
            }
        ]

        result = validate_financial_content(pages)

        self.assertEqual(result["status"], "accepted")

    def test_unrelated_document(self):
        pages = [
            {
                "page_number": 1,
                "text": "Welcome to our restaurant. "
                        "Our menu includes pizza and burgers."
            }
        ]

        result = validate_financial_content(pages)

        self.assertEqual(result["status"], "rejected")

    def test_empty_pages(self):
        result = validate_financial_content([])

        self.assertEqual(result["status"], "rejected")

    def test_empty_text(self):
        pages = [{"page_number": 1, "text": "   "}]

        result = validate_financial_content(pages)

        self.assertEqual(result["status"], "rejected")


if __name__ == "__main__":
    unittest.main()
