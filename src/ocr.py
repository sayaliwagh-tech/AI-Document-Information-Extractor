
import pytesseract
from PIL import Image

# Configure the Tesseract executable
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def extract_text_from_image(image: Image.Image) -> str:
    """Extract text from an image using Tesseract OCR."""

    text = pytesseract.image_to_string(image)

    return text.strip()
