from __future__ import annotations

from pathlib import Path

from PIL import Image
import pytesseract
from pytesseract import TesseractNotFoundError

from app.core.config import get_settings


class OCRAgent:
    """Recognize JD text from one or more images."""

    def __init__(self) -> None:
        settings = get_settings()
        if settings.tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd

    def run(self, image_paths: list[str]) -> str:
        if not self.is_available():
            return (
                "[OCR unavailable: Tesseract is not installed or not configured. "
                "Please install Tesseract or paste JD text in the web form.]"
            )
        texts: list[str] = []
        for image_path in image_paths:
            try:
                image = Image.open(image_path)
                text = pytesseract.image_to_string(image, lang="chi_sim+eng")
                texts.append(text.strip())
            except TesseractNotFoundError:
                return (
                    "[OCR unavailable: Tesseract is not installed or not configured. "
                    "Please install Tesseract or paste JD text in the web form.]"
                )
            except Exception as exc:
                texts.append(f"[OCR failed for {Path(image_path).name}: {exc}]")
        return "\n\n".join(text for text in texts if text)

    def is_available(self) -> bool:
        try:
            pytesseract.get_tesseract_version()
            return True
        except Exception:
            return False
