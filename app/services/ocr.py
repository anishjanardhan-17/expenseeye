import asyncio
from typing import Optional
import pytesseract
from PIL import Image
import easyocr
import os

_easyocr_reader = None

def _get_easyocr_reader():
    global _easyocr_reader
    if _easyocr_reader is None:
        # Load English by default; extendable
        _easyocr_reader = easyocr.Reader(["en"], gpu=False)
    return _easyocr_reader

async def extract_text(image_path: str) -> str:
    if not os.path.exists(image_path):
        return ""

    loop = asyncio.get_event_loop()

    def _run_ocr() -> str:
        try:
            # Try EasyOCR first (handles many receipts robustly)
            reader = _get_easyocr_reader()
            result = reader.readtext(image_path, detail=0, paragraph=True)
            text_easy = "\n".join(result)
            if len(text_easy.strip()) > 10:
                return text_easy
        except Exception:
            pass
        try:
            # Fallback to Tesseract
            img = Image.open(image_path)
            text_tess = pytesseract.image_to_string(img)
            return text_tess
        except Exception:
            return ""

    return await loop.run_in_executor(None, _run_ocr)
