
from pathlib import Path

import pytesseract
from PIL import Image


def load_image(file_path):
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"Image not found: {file_path}")

    try:
        with Image.open(file_path) as image:
            image = image.convert("RGB")
            extracted_text = pytesseract.image_to_string(image)

    except Exception as e:
        raise RuntimeError(f"Failed to process image: {e}") from e

    if not extracted_text.strip():
        raise ValueError("No readable text found in the image.")

    return [
        {
            "page_number": 1,
            "text": extracted_text
        }
    ]
