"""Optional Ultralytics detector adapter (lazy dependency loading)."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np


class YoloPlateDetector:
    def __init__(self, weights: str | Path, confidence: float = 0.25, image_size: int = 640,
                 device: str | None = None) -> None:
        path = Path(weights)
        if not path.is_file():
            raise FileNotFoundError(f"Detector weights not found: {path}")
        if not 0 < confidence <= 1:
            raise ValueError("confidence must be in (0, 1]")
        try:
            from ultralytics import YOLO
        except ImportError as exc:
            raise ImportError("Install the optional detector dependency: pip install -e '.[vision]'") from exc
        self.model = YOLO(str(path))
        self.confidence = confidence
        self.image_size = image_size
        self.device = device

    def predict(self, image: np.ndarray) -> list[dict[str, Any]]:
        results = self.model.predict(
            source=image, conf=self.confidence, imgsz=self.image_size,
            device=self.device, verbose=False,
        )
        detections: list[dict[str, Any]] = []
        for result in results:
            if result.boxes is None:
                continue
            for box in result.boxes:
                x1, y1, x2, y2 = map(float, box.xyxy[0].tolist())
                detections.append({
                    "bbox": [x1, y1, x2, y2],
                    "confidence": float(box.conf[0].item()),
                    "class_id": int(box.cls[0].item()),
                })
        return detections
