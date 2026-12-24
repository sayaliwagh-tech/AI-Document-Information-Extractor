
import pymupdf
import pytesseract
from PIL import Image
from io import BytesIO

# Configure Tesseract on Windows
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def process_pdf(file_bytes):
    """Extract text from normal and scanned PDFs."""

    pdf_document = pymupdf.open(
        stream=file_bytes,
        filetype="pdf"
    )

    extracted_pages = []
    ocr_pages = 0

    try:
        for page_number, page in enumerate(pdf_document):

            # First, try extracting selectable PDF text
            page_text = page.get_text().strip()

            # If no text exists, use OCR
            if not page_text:
                pix = page.get_pixmap(
                    matrix=pymupdf.Matrix(2, 2),
                    alpha=False
                )

                image = Image.open(
                    BytesIO(pix.tobytes("png"))
                )

                page_text = pytesseract.image_to_string(
                    image
                ).strip()

                ocr_pages += 1

            extracted_pages.append(
                f"--- Page {page_number + 1} ---\n{page_text}"
            )

    finally:
        pdf_document.close()

    full_text = "\n\n".join(extracted_pages).strip()

    return {
        "page_count": len(extracted_pages),
        "text": full_text,
        "has_text": bool(full_text),
        "ocr_pages": ocr_pages
    }
