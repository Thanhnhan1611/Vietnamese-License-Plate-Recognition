"""Reusable preprocessing logic for controlled experiments."""
from __future__ import annotations

import numpy as np

from alpr.preprocessing import preprocess
from alpr.quality import QualityStats, adaptive_preprocess


def preprocess_for_method(
    image: np.ndarray,
    method: str,
    low_brightness: float = 75.0,
    low_contrast: float = 28.0,
) -> tuple[np.ndarray, str, QualityStats | None]:
    """Apply one fixed transform or the transparent adaptive selector."""
    if method == "adaptive":
        return adaptive_preprocess(
            image,
            low_brightness=low_brightness,
            low_contrast=low_contrast,
        )
    return preprocess(image, method), method, None
