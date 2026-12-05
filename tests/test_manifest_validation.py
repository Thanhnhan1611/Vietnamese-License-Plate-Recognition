import json

import cv2
import numpy as np

from scripts.validate_manifest import validate_rows


def test_manifest_validation_detects_duplicate_and_bad_bbox(tmp_path):
    image = np.full((40, 100, 3), 120, dtype=np.uint8)
    path = tmp_path / "plate.jpg"
    assert cv2.imwrite(str(path), image)
    rows = [
        {
            "image_path": "plate.jpg",
            "ground_truth": "59A-123.45",
            "group_id": "vehicle1",
            "condition": "normal",
            "split": "train",
            "x1": "10",
            "y1": "10",
            "x2": "90",
            "y2": "30",
        },
        {
            "image_path": "plate.jpg",
            "ground_truth": "59A-123.45",
            "group_id": "vehicle1",
            "condition": "normal",
            "split": "test",
            "x1": "90",
            "y1": "30",
            "x2": "10",
            "y2": "10",
        },
    ]
    report = validate_rows(rows, tmp_path)
    codes = [issue["code"] for issue in report["issues"]]
    assert "duplicate_image_path" in codes
    assert "exact_duplicate_cross_split" in codes
    assert "invalid_bbox_geometry" in codes
    assert report["errors"] >= 1
    # Reports must not expose plate transcriptions or group identifiers.
    serialized = json.dumps(report)
    assert "59A12345" not in serialized
    assert "vehicle1" not in serialized


def test_manifest_validation_handles_missing_image(tmp_path):
    rows = [{"image_path": "missing.jpg", "ground_truth": "59A123", "group_id": "g1"}]
    report = validate_rows(rows, tmp_path)
    assert report["existing_image_files"] == 0
    assert any(issue["code"] == "image_not_found" for issue in report["issues"])
