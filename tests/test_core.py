import numpy as np
import pytest

from alpr.metrics import corpus_cer, edit_distance, exact_match_accuracy, normalize_plate
from alpr.preprocessing import adaptive_threshold, gamma_correct, preprocess
from alpr.quality import adaptive_preprocess, assess_quality


def test_normalize_plate():
    assert normalize_plate("59A1-123.45") == "59A112345"


def test_edit_distance_and_cer():
    assert edit_distance("ABC", "ADC") == 1
    assert corpus_cer(["ABC", "12"], ["ADC", "12"]) == pytest.approx(1 / 5)


def test_exact_match():
    assert exact_match_accuracy(["A1", "B2"], ["A1", "B3"]) == 0.5


def test_metric_length_validation():
    with pytest.raises(ValueError):
        corpus_cer(["A"], [])
    with pytest.raises(ValueError):
        exact_match_accuracy([], [])


def test_preprocessing_shapes():
    image = np.full((40, 120, 3), 80, dtype=np.uint8)
    assert preprocess(image, "original").shape == image.shape
    assert preprocess(image, "grayscale").shape == image.shape[:2]
    assert gamma_correct(image).shape == image.shape
    assert adaptive_threshold(image).shape == image.shape[:2]


def test_invalid_method():
    with pytest.raises(ValueError):
        preprocess(np.zeros((10, 10), dtype=np.uint8), "not-a-method")


def test_quality_and_adaptive_selector():
    dark = np.full((40, 120, 3), 20, dtype=np.uint8)
    stats = assess_quality(dark)
    assert stats.brightness == pytest.approx(20)
    processed, method, _ = adaptive_preprocess(dark)
    assert method == "gamma"
    assert processed.shape == dark.shape


def test_invalid_image():
    with pytest.raises(ValueError):
        assess_quality(np.array([]))
