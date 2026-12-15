from pathlib import Path

import pymupdf


def load_pdf(file_path, ocr_language="eng"):
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"PDF not found: {file_path}")

    pages = []

    try:
        with pymupdf.open(file_path) as document:
            for page_number, page in enumerate(document, start=1):
                text = page.get_text()

                # Scanned pages often contain no selectable text. OCR only
                # those pages so normal PDFs keep the faster native path.
                if not text.strip():
                    text_page = page.get_textpage_ocr(
                        language=ocr_language,
                        dpi=300,
                    )
                    text = page.get_text(textpage=text_page)

                if text.strip():
                    pages.append({
                        "page_number": page_number,
                        "text": text,
                    })

    except Exception as e:
        raise RuntimeError(f"Failed to process PDF: {e}") from e

    return pages
