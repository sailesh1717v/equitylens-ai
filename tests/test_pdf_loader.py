import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from ingestion.pdf_loader import load_pdf


class TestPDFLoader(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.pdf_path = Path(self.temp_dir.name) / "sample.pdf"
        self.pdf_path.write_bytes(b"%PDF-test")

    def tearDown(self):
        self.temp_dir.cleanup()

    @patch("ingestion.pdf_loader.pymupdf.open")
    def test_extracts_text_from_digital_pdf_without_ocr(self, mock_open):
        page = MagicMock()
        page.get_text.return_value = "Revenue increased by 12%."
        document = MagicMock()
        document.__enter__.return_value = [page]
        mock_open.return_value = document

        result = load_pdf(self.pdf_path)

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

        result = load_pdf(self.pdf_path)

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

        self.assertEqual(load_pdf(self.pdf_path), [])

    def test_missing_file_raises_file_not_found(self):
        missing_path = self.pdf_path.parent / "missing.pdf"
        with self.assertRaises(FileNotFoundError):
            load_pdf(missing_path)


if __name__ == "__main__":
    unittest.main()
