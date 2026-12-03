import os

import pytesseract
from PIL import Image


class OCRService:

    def __init__(self, tesseract_path=None):

        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path

    def extract_text(self, image_path):

        if not os.path.exists(image_path):
            raise FileNotFoundError(
                f"Image not found: {image_path}"
            )

        image = Image.open(image_path)

        # Convert to RGB without applying aggressive preprocessing
        image = image.convert("RGB")

        # OCR configuration
        text = pytesseract.image_to_string(
            image,
            config="--psm 6"
        )

        return text.strip()