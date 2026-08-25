from pathlib import Path

from pypdf import PdfReader

from PIL import Image

import pytesseract


def extract_pdf_text(
    file_path: str
) -> str:

    reader = PdfReader(
        file_path
    )

    pages = []

    for page in reader.pages:

        text = page.extract_text()

        if text:

            pages.append(text)


    return "\n\n".join(pages)


def extract_image_text(
    file_path: str
) -> str:

    image = Image.open(
        file_path
    )

    text = pytesseract.image_to_string(
        image
    )

    return text


def extract_report_text(
    file_path: str
) -> str:

    extension = Path(
        file_path
    ).suffix.lower()


    if extension == ".pdf":

        return extract_pdf_text(
            file_path
        )


    if extension in [
        ".png",
        ".jpg",
        ".jpeg",
        ".webp"
    ]:

        return extract_image_text(
            file_path
        )


    raise ValueError(
        f"Unsupported file type: {extension}"
    )