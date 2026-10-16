"""
OCR service - extracts text from medical reports (PDFs, images).
"""
import logging
from pathlib import Path
from typing import Optional

import pytesseract
from PIL import Image
from pdf2image import convert_from_path

logger = logging.getLogger(__name__)


# Tesseract path (Windows default)
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if Path(TESSERACT_PATH).exists():
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH
    logger.info(f"Tesseract configured at {TESSERACT_PATH}")
else:
    logger.warning(f"Tesseract not found at {TESSERACT_PATH}")


class OCRService:
    """Service for extracting text from medical reports."""

    @staticmethod
    def extract_from_image(file_path: str, language: str = "eng") -> tuple[str, Optional[str]]:
        """Extract text from an image file using Tesseract."""
        try:
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image, lang=language)

            try:
                data = pytesseract.image_to_data(
                    image, lang=language, output_type=pytesseract.Output.DICT
                )
                confidences = [int(c) for c in data["conf"] if int(c) > 0]
                avg_conf = sum(confidences) / len(confidences) if confidences else 0
                confidence = f"{avg_conf:.1f}%"
            except Exception:
                confidence = None

            logger.info(f"OCR extracted {len(text)} chars from {file_path}")
            return text.strip(), confidence

        except Exception as e:
            logger.error(f"OCR failed for {file_path}: {e}")
            raise RuntimeError(f"OCR failed: {str(e)}")

    @staticmethod
    def extract_from_pdf(file_path: str, language: str = "eng") -> tuple[str, Optional[str]]:
        """Extract text from a PDF by converting pages to images, then OCR."""
        try:
            pages = convert_from_path(file_path, dpi=200)

            full_text_parts = []
            all_confidences = []

            for i, page in enumerate(pages):
                page_text = pytesseract.image_to_string(page, lang=language)
                full_text_parts.append(f"--- Page {i + 1} ---\n{page_text.strip()}")

                try:
                    data = pytesseract.image_to_data(
                        page, lang=language, output_type=pytesseract.Output.DICT
                    )
                    confidences = [int(c) for c in data["conf"] if int(c) > 0]
                    if confidences:
                        all_confidences.extend(confidences)
                except Exception:
                    pass

            full_text = "\n\n".join(full_text_parts)
            avg_conf = (
                f"{sum(all_confidences) / len(all_confidences):.1f}%"
                if all_confidences
                else None
            )

            logger.info(f"OCR extracted {len(full_text)} chars from PDF {file_path}")
            return full_text.strip(), avg_conf

        except Exception as e:
            logger.error(f"PDF OCR failed for {file_path}: {e}")
            raise RuntimeError(f"PDF OCR failed: {str(e)}")

    @staticmethod
    def extract_text(file_path: str, mime_type: str, language: str = "eng") -> tuple[str, Optional[str]]:
        """Auto-detect file type and extract text."""
        path = Path(file_path)
        suffix = path.suffix.lower()

        if suffix == ".pdf" or "pdf" in mime_type.lower():
            return OCRService.extract_from_pdf(file_path, language=language)

        if suffix in [".jpg", ".jpeg", ".png", ".webp", ".tiff", ".bmp"]:
            return OCRService.extract_from_image(file_path, language=language)

        raise ValueError(f"Unsupported file type: {suffix}")