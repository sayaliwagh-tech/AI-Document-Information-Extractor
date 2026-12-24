
import pytesseract
from PIL import Image
from pathlib import Path

# Tell Python where Tesseract is installed
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

# Locate the invoice image
image_path = (
    Path(__file__).parent
    / "sample_documents"
    / "test_invoice.png"
)

# Open the image
image = Image.open(image_path)

# Extract text using OCR
text = pytesseract.image_to_string(image)

print("----- OCR RESULT -----")
print(text)
