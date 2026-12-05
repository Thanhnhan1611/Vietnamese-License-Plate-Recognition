import numpy as np

from scripts.run_ocr_ablation import preprocess_for_method


def test_adaptive_preprocessing_is_supported():
    dark = np.full((48, 160, 3), 20, dtype=np.uint8)
    transformed, selected, quality = preprocess_for_method(dark, "adaptive")
    assert transformed.shape == dark.shape
    assert selected == "gamma"
    assert quality is not None
    assert quality.brightness == 20


def test_fixed_preprocessing_returns_no_quality_metrics():
    image = np.full((48, 160, 3), 120, dtype=np.uint8)
    transformed, selected, quality = preprocess_for_method(image, "clahe")
    assert transformed.shape == image.shape[:2]
    assert selected == "clahe"
    assert quality is None
