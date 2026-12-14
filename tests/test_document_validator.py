
import tempfile
import unittest
from pathlib import Path

from ingestion.document_validator import detect_file_type


class TestDocumentValidator(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_file(self, filename, content):
        file_path = self.folder / filename
        file_path.write_bytes(content)
        return file_path

    def test_pdf_detection(self):
        file_path = self.create_file(
            "report.pdf",
            b"%PDF-1.7"
        )

        result = detect_file_type(file_path)

        self.assertEqual(result["status"], "accepted")
        self.assertEqual(result["file_type"], "pdf")

    def test_png_detection(self):
        file_path = self.create_file(
            "report.png",
            b"\x89PNG\r\n\x1a\n"
        )

        result = detect_file_type(file_path)

        self.assertEqual(result["status"], "accepted")
        self.assertEqual(result["file_type"], "image")
        self.assertEqual(result["format"], "png")

    def test_jpeg_detection(self):
        file_path = self.create_file(
            "report.jpg",
            b"\xff\xd8\xff"
        )

        result = detect_file_type(file_path)

        self.assertEqual(result["status"], "accepted")
        self.assertEqual(result["file_type"], "image")
        self.assertEqual(result["format"], "jpeg")

    def test_unsupported_file(self):
        file_path = self.create_file(
            "report.txt",
            b"This is a text file"
        )

        result = detect_file_type(file_path)

        self.assertEqual(result["status"], "rejected")

    def test_missing_file(self):
        result = detect_file_type(
            self.folder / "missing.pdf"
        )

        self.assertEqual(result["status"], "rejected")


if __name__ == "__main__":
    unittest.main()
