import unittest

from ingestion.metadata_extractor import (
    detect_company,
    detect_financial_year
)


class TestMetadataExtractor(unittest.TestCase):

    def setUp(self):
        self.pages = [
            {
                "page_number": 1,
                "text": """
                Company Name: Infosys Limited
                Financial Year: FY2025
                Annual Report
                """
            }
        ]

    def test_detect_company(self):
        result = detect_company(self.pages)
        self.assertEqual(result, "Infosys Limited")

    def test_detect_financial_year(self):
        result = detect_financial_year(self.pages)
        self.assertEqual(result, "FY2025")

    def test_company_not_found(self):
        pages = [{"page_number": 1, "text": "Annual Report"}]
        self.assertIsNone(detect_company(pages))

    def test_financial_year_not_found(self):
        pages = [{"page_number": 1, "text": "Annual Report"}]
        self.assertIsNone(detect_financial_year(pages))

    def test_detect_current_year_with_comparative_year(self):
        pages = [{
            "page_number": 1,
            "text": """
            Previous Financial Year: FY2024
            Current Financial Year: FY2025
            """
        }]
        result = detect_financial_year(pages)
        self.assertEqual(result, "FY2025")

    def test_detect_parent_company_when_subsidiary_is_mentioned(self):
        pages = [{
            "page_number": 1,
            "text": """
            Company Name: Infosys Limited

            Subsidiary: Infosys BPM Limited
            Subsidiary: EdgeVerve Systems Limited
            """
        }]
        result = detect_company(pages)
        self.assertEqual(result, "Infosys Limited")

    def test_detect_company_from_report_title(self):
        pages = [{
            "page_number": 1,
            "text": """
            INFOSYS LIMITED
            Annual Report FY2025
            """
        }]
        result = detect_company(pages)
        self.assertEqual(result, "INFOSYS LIMITED")

    def test_detect_infosys_from_document_header(self):
        pages = [
            {
                "page_number": 1,
                "text": "Infosys Limited | 1\nAdditional Information\nRatio Analysis"
            }
        ]
        result = detect_company(pages)
        self.assertEqual(result, "Infosys Limited")


if __name__ == "__main__":
    unittest.main()