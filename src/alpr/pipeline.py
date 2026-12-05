"""End-to-end ALPR inference pipeline."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import cv2
import numpy as np

from alpr.detector import YoloPlateDetector
from alpr.metrics import normalize_plate
from alpr.ocr import EasyOcrReader
from alpr.postprocessing import check_plate
from alpr.preprocessing import preprocess
from alpr.quality import adaptive_preprocess


class ALPRPipeline:
    def __init__(
        self,
        detector_weights: str | Path,
        preprocessing_method: str = "adaptive",
        confidence: float = 0.25,
        gpu: bool = False,
        device: str | None = None,
    ) -> None:
        self.detector = YoloPlateDetector(detector_weights, confidence=confidence, device=device)
        self.ocr = EasyOcrReader(gpu=gpu)
        self.preprocessing_method = preprocessing_method

    def predict(self, image_bgr: np.ndarray) -> list[dict[str, Any]]:
        if not isinstance(image_bgr, np.ndarray) or image_bgr.size == 0:
            raise ValueError("Input must be a non-empty BGR numpy image")
        if image_bgr.ndim != 3 or image_bgr.shape[2] != 3:
            raise ValueError("Input must have shape (height, width, 3) in BGR order")

        height, width = image_bgr.shape[:2]
        output: list[dict[str, Any]] = []
        for detection in self.detector.predict(image_bgr):
            x1, y1, x2, y2 = detection["bbox"]
            x1, y1 = max(0, int(x1)), max(0, int(y1))
            x2, y2 = min(width, int(x2)), min(height, int(y2))
            if x2 <= x1 or y2 <= y1:
                continue
            crop = image_bgr[y1:y2, x1:x2]
            if self.preprocessing_method == "adaptive":
                processed, selected, quality = adaptive_preprocess(crop)
                quality_values = quality.to_dict()
            else:
                processed = preprocess(crop, self.preprocessing_method)
                selected, quality_values = self.preprocessing_method, None
            raw = self.ocr.read_text(processed)
            checked = check_plate(raw)
            output.append({
                "bbox": [x1, y1, x2, y2],
                "detection_confidence": detection["confidence"],
                "raw_text": raw,
                "normalized_text": normalize_plate(raw),
                "format_status": checked.status,
                "format_pattern": checked.pattern,
                "format_suggestions": list(checked.suggestions),
                "preprocessing_method": selected,
                "quality": quality_values,
            })
        return output


def read_image(path: str | Path) -> np.ndarray:
    image = cv2.imread(str(path))
    if image is None:
        raise FileNotFoundError(f"Could not read image: {path}")
    return image
