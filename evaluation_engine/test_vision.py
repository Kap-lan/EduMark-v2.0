import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

image_path = "test_script.jpeg"

with open(image_path, "rb") as f:
    image_bytes = f.read()


response = client.models.generate_content(
    model=os.getenv("GEMINI_MODEL"),
    contents=[
        types.Part.from_bytes(
            data=image_bytes,
            mime_type="image/jpeg"
        ),
        """
Read the handwritten text in this image.

Transcribe exactly what the student wrote.

Do not correct spelling.
Do not rewrite the answer.
Do not add words that are not visible.

Return only the transcription.
"""
    ]
)

print("\n===== GEMINI VISION OCR TEST =====\n")
print(response.text)