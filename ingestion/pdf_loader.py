
from pathlib import Path
import pymupdf

def load_pdf(file_path):
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")

    pages = []

    try:
        with pymupdf.open(file_path) as document:
            for page_number, page in enumerate(document, start=1):
                text = page.get_text()

                if text.strip():
                    pages.append({
                        "page_number": page_number,
                        "text": text
                    })

    except Exception as e:
        raise RuntimeError(f"Failed to process PDF: {e}") from e

    return pages
