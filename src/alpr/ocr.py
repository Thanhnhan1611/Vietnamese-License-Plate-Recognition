"""Optional EasyOCR adapter. Model is loaded once per adapter instance."""
from __future__ import annotations

from typing import Any

import numpy as np


class EasyOcrReader:
    def __init__(self, languages: list[str] | None = None, gpu: bool = False) -> None:
        try:
            import easyocr
        except ImportError as exc:
            raise ImportError("Install the optional OCR dependency: pip install -e '.[ocr]'") from exc
        self.reader = easyocr.Reader(languages or ["en"], gpu=gpu)

    def predict(self, image: np.ndarray) -> list[dict[str, Any]]:
        if not isinstance(image, np.ndarray) or image.size == 0:
            raise ValueError("OCR image must be a non-empty numpy array")
        return [
            {"text": str(text), "confidence": float(score), "bbox": box}
            for box, text, score in self.reader.readtext(image, detail=1, paragraph=False)
        ]

    def read_text(self, image: np.ndarray) -> str:
        regions = self.predict(image)
        return "".join(region["text"] for region in regions)
