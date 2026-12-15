import unittest
from unittest.mock import MagicMock, patch

from ingestion.pdf_loader import load_pdf


class TestPDFLoader(unittest.TestCase):

    @patch("ingestion.pdf_loader.pymupdf.open")
    def test_extracts_text_from_digital_pdf_without_ocr(self, mock_open):
        page = MagicMock()
        page.get_text.return_value = "Revenue increased by 12%."
        document = MagicMock()
        document.__enter__.return_value = [page]
        mock_open.return_value = document

        result = load_pdf("report.pdf")

        self.assertEqual(result[0]["page_number"], 1)
        self.assertEqual(result[0]["text"], "Revenue increased by 12%.")
        page.get_textpage_ocr.assert_not_called()

    @patch("ingestion.pdf_loader.pymupdf.open")
    def test_uses_ocr_when_page_has_no_selectable_text(self, mock_open):
        page = MagicMock()
        page.get_text.side_effect = ["", "Scanned report text."]
        page.get_textpage_ocr.return_value = MagicMock()
        document = MagicMock()
        document.__enter__.return_value = [page]
        mock_open.return_value = document

        result = load_pdf("scanned_report.pdf")

        self.assertEqual(result[0]["text"], "Scanned report text.")
        page.get_textpage_ocr.assert_called_once_with(
            language="eng",
            dpi=300,
        )

    @patch("ingestion.pdf_loader.pymupdf.open")
    def test_skips_page_when_native_and_ocr_text_are_empty(self, mock_open):
        page = MagicMock()
        page.get_text.side_effect = ["", ""]
        page.get_textpage_ocr.return_value = MagicMock()
        document = MagicMock()
        document.__enter__.return_value = [page]
        mock_open.return_value = document

        self.assertEqual(load_pdf("blank.pdf"), [])

    def test_missing_file_raises_file_not_found(self):
        with self.assertRaises(FileNotFoundError):
            load_pdf("this-file-does-not-exist.pdf")


if __name__ == "__main__":
    unittest.main()
