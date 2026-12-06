"""Deterministic preprocessing methods for license-plate crops."""
from __future__ import annotations

from collections.abc import Callable

import cv2
import numpy as np


def validate_image(image: np.ndarray) -> np.ndarray:
    if not isinstance(image, np.ndarray) or image.size == 0:
        raise ValueError("image must be a non-empty numpy array")
    if image.ndim not in (2, 3):
        raise ValueError("image must be grayscale or a color image")
    if image.ndim == 3 and image.shape[2] not in (3, 4):
        raise ValueError("color image must have 3 (BGR) or 4 (BGRA) channels")
    return image


def to_grayscale(image: np.ndarray) -> np.ndarray:
    image = validate_image(image)
    if image.ndim == 2:
        return image.copy()
    code = cv2.COLOR_BGRA2GRAY if image.shape[2] == 4 else cv2.COLOR_BGR2GRAY
    return cv2.cvtColor(image, code)


def clahe(image: np.ndarray, clip_limit: float = 2.0) -> np.ndarray:
    if clip_limit <= 0:
        raise ValueError("clip_limit must be positive")
    gray = to_grayscale(image)
    return cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(8, 8)).apply(gray)


def gamma_correct(image: np.ndarray, gamma: float = 0.7) -> np.ndarray:
    image = validate_image(image)
    if gamma <= 0:
        raise ValueError("gamma must be positive")
    table = np.array([((i / 255.0) ** gamma) * 255 for i in range(256)], dtype=np.uint8)
    return cv2.LUT(image, table)


def bilateral_denoise(image: np.ndarray, diameter: int = 5) -> np.ndarray:
    image = validate_image(image)
    if diameter < 1:
        raise ValueError("diameter must be >= 1")
    return cv2.bilateralFilter(image, diameter, 35, 35)


def unsharp_mask(image: np.ndarray, amount: float = 0.8, sigma: float = 1.0) -> np.ndarray:
    image = validate_image(image)
    if amount < 0 or sigma <= 0:
        raise ValueError("amount must be >= 0 and sigma must be positive")
    blurred = cv2.GaussianBlur(image, (0, 0), sigma)
    return cv2.addWeighted(image, 1.0 + amount, blurred, -amount, 0)


def adaptive_threshold(image: np.ndarray, block_size: int = 31, c: int = 11) -> np.ndarray:
    gray = to_grayscale(image)
    if block_size < 3 or block_size % 2 == 0:
        raise ValueError("block_size must be odd and >= 3")
    return cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, block_size, c
    )


_METHODS: dict[str, Callable[[np.ndarray], np.ndarray]] = {
    "original": lambda image: validate_image(image).copy(),
    "grayscale": to_grayscale,
    "clahe": clahe,
    "gamma": gamma_correct,
    "bilateral": bilateral_denoise,
    "sharpen": unsharp_mask,
    "adaptive_threshold": adaptive_threshold,
}


def preprocess(image: np.ndarray, method: str) -> np.ndarray:
    """Apply exactly one named transform."""
    if method not in _METHODS:
        raise ValueError(f"Unknown method {method!r}; choose from {sorted(_METHODS)}")
    return _METHODS[method](image)
