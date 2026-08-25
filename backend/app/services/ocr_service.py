from pathlib import Path
import os
import pytesseract
from PIL import Image

# Fallback: If system PATH fails on Windows, set explicit path automatically
DEFAULT_WIN_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if os.name == "nt" and os.path.exists(DEFAULT_WIN_PATH):
    pytesseract.pytesseract.tesseract_cmd = DEFAULT_WIN_PATH


def extract_text_from_image(file_path: str) -> str:
    """
    Extract text from an image using Tesseract OCR.
    """
    with Image.open(file_path) as image:
        # Convert to RGB to ensure compatibility across image formats
        rgb_image = image.convert("RGB")
        text = pytesseract.image_to_string(rgb_image)

    return text.strip()


def extract_text_from_file(file_path: str) -> str:
    """
    Determine file type and extract text.
    """
    path = Path(file_path)
    extension = path.suffix.lower()

    if extension in [".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff"]:
        return extract_text_from_image(file_path)

    elif extension == ".pdf":
        raise NotImplementedError(
            "PDF OCR will be added in the next step."
        )

    else:
        raise ValueError(
            f"Unsupported file type: {extension}"
        )