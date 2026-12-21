
import pymupdf
import pytesseract
from PIL import Image
from pathlib import Path
import io

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def extract_pdf_text(
    pdf_path,
    pages=None,
    language="en",
    force_ocr=False
):
    pdf_path = Path(pdf_path)

    if not pdf_path.exists() or not pdf_path.is_file():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    ocr_language = {
        "en": "eng",
        "hi": "hin"
    }.get(language, "eng")

    document = pymupdf.open(pdf_path)
    extracted_pages = []

    selected_pages = (
        range(len(document))
        if pages is None
        else [page_number - 1 for page_number in pages]
    )

    try:
        for page_index in selected_pages:

            if page_index < 0 or page_index >= len(document):
                raise ValueError(
                    f"Invalid page number: {page_index + 1}"
                )

            page = document[page_index]
            text = page.get_text("text").strip()
            extraction_method = "native"

            if force_ocr or not text:
                pixmap = page.get_pixmap(dpi=300)
                image = Image.open(
                    io.BytesIO(pixmap.tobytes("png"))
                )

                text = pytesseract.image_to_string(
                    image,
                    lang=ocr_language
                ).strip()

                extraction_method = "ocr"

            extracted_pages.append({
                "page": page_index + 1,
                "text": text,
                "method": extraction_method,
                "language": language
            })

    finally:
        document.close()

    return extracted_pages
