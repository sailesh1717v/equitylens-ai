
import unittest

from ingestion.document_classifier import classify_document


class TestDocumentClassifier(unittest.TestCase):

    def test_annual_report(self):
        pages = [
            {"page_number": 1, "text": "Annual Report 2025"},
            {"page_number": 2, "text": "Financial statements"}
        ]

        self.assertEqual(classify_document(pages), "annual_report")

    def test_quarterly_results(self):
        pages = [
            {
                "page_number": 1,
                "text": "Unaudited Financial Results for the Quarter Ended"
            }
        ]

        self.assertEqual(
            classify_document(pages), "quarterly_results"
        )

    def test_investor_presentation(self):
        pages = [
            {"page_number": 1, "text": "Investor Presentation FY2025"}
        ]

        self.assertEqual(
            classify_document(pages), "investor_presentation"
        )

    def test_general_financial_report(self):
        pages = [
            {
                "page_number": 1,
                "text": "Sample Financial Document"
            }
        ]

        self.assertEqual(
            classify_document(pages), "financial_report"
        )

    def test_annual_report_with_quarterly_references(self):
        pages = [
            {"page_number": 1, "text": "Annual Report FY2025"},
            {
                "page_number": 2,
                "text": "Quarter ended March 2025. "
                        "Quarter ended December 2024. "
                        "Quarter ended September 2024."
            }
        ]

        self.assertEqual(classify_document(pages), "annual_report")

    def test_unknown_document(self):
        pages = [
            {"page_number": 1, "text": "Welcome to our company"}
        ]

        self.assertEqual(classify_document(pages), "unknown")

    def test_empty_pages(self):
        self.assertEqual(classify_document([]), "unknown")

    def test_financial_analysis(self):
        pages = [
            {
                "page_number": 1,
                "text": "Infosys Limited Additional Information Ratio Analysis"
            }
        ]

        self.assertEqual(
            classify_document(pages),
            "financial_analysis"
        )


if __name__ == "__main__":
    unittest.main()
