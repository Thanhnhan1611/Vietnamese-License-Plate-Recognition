"""Transparent heuristic image-quality measurements and preprocessing selection.

The thresholds are starting heuristics, not learned or universally valid cut-offs.
Calibrate on validation data and freeze them before evaluating the test split.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

import cv2
import numpy as np

from alpr.preprocessing import preprocess, to_grayscale, validate_image


@dataclass(frozen=True)
class QualityStats:
    brightness: float
    contrast: float
    sharpness: float

    def to_dict(self) -> dict[str, float]:
        return asdict(self)


def assess_quality(image: np.ndarray) -> QualityStats:
    image = validate_image(image)
    gray = to_grayscale(image)
    return QualityStats(
        brightness=float(np.mean(gray)),
        contrast=float(np.std(gray)),
        sharpness=float(cv2.Laplacian(gray, cv2.CV_64F).var()),
    )


def adaptive_preprocess(
    image: np.ndarray,
    low_brightness: float = 75.0,
    low_contrast: float = 28.0,
) -> tuple[np.ndarray, str, QualityStats]:
    """Choose one transform using simple, inspectable rules.

    Blur is measured and returned as metadata, but is not automatically passed
    through a denoiser: denoising a blurred crop can remove character edges.
    That decision should be a separately tested experiment.
    """
    stats = assess_quality(image)
    if stats.brightness < low_brightness:
        method = "gamma"
    elif stats.contrast < low_contrast:
        method = "clahe"
    else:
        method = "original"
    return preprocess(image, method), method, stats
