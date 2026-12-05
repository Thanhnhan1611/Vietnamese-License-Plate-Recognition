import pytest

from scripts.compare_ocr_runs import compare_prediction_files


def _row(path, method, prediction):
    return {
        "image_path": path,
        "group_id": "g1" if path in {"a.jpg", "b.jpg"} else path,
        "ground_truth": "A1",
        "prediction": prediction,
        "method": method,
    }


def test_paired_comparison_requires_same_samples_and_groups():
    baseline = {
        "a.jpg": _row("a.jpg", "original", ""),
        "b.jpg": _row("b.jpg", "original", "A1"),
        "c.jpg": _row("c.jpg", "original", ""),
    }
    candidate = {
        "a.jpg": _row("a.jpg", "adaptive", "A1"),
        "b.jpg": _row("b.jpg", "adaptive", "A1"),
        "c.jpg": _row("c.jpg", "adaptive", "A1"),
    }
    result = compare_prediction_files(baseline, candidate, n_resamples=200, seed=10)
    assert result["baseline_accuracy"] == pytest.approx(1 / 3)
    assert result["candidate_accuracy"] == pytest.approx(1.0)
    assert result["observed_delta"] == pytest.approx(2 / 3)
    assert result["n_groups"] == 2


def test_paired_comparison_rejects_different_ground_truth():
    baseline = {"a.jpg": _row("a.jpg", "original", "A1")}
    candidate = {"a.jpg": {**_row("a.jpg", "adaptive", "A1"), "ground_truth": "B2"}}
    with pytest.raises(ValueError, match="Ground-truth mismatch"):
        compare_prediction_files(baseline, candidate, n_resamples=100)
