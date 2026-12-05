import pytest

from scripts.split_manifest import split_rows


def test_group_and_plate_never_cross_splits():
    rows = [
        {"image_path": "a.jpg", "group_id": "vehicle1", "plate_text": "59A-123"},
        {"image_path": "b.jpg", "group_id": "vehicle1", "plate_text": "59A123"},
        {"image_path": "c.jpg", "group_id": "vehicle2", "plate_text": "51B-456"},
        {"image_path": "d.jpg", "group_id": "vehicle3", "plate_text": "30C-789"},
        {"image_path": "e.jpg", "group_id": "vehicle4", "plate_text": "43D-111"},
    ]
    result = split_rows(rows, 0.6, 0.2, 7)
    assert set(result) == {"train", "val", "test"}
    assert all(result.values())
    mapping = {}
    for split, samples in result.items():
        for row in samples:
            keys = (row["group_id"], row["plate_text"].replace("-", ""))
            for key in keys:
                assert key not in mapping or mapping[key] == split
                mapping[key] = split


def test_missing_group_keys_fail_closed():
    with pytest.raises(ValueError):
        split_rows([{"image_path": "a.jpg", "plate_text": ""}], 0.8, 0.1, 1)


def test_not_enough_groups_fail_closed():
    rows = [
        {"image_path": "a.jpg", "plate_text": "A1"},
        {"image_path": "b.jpg", "plate_text": "A1"},
    ]
    with pytest.raises(ValueError):
        split_rows(rows, 0.8, 0.1, 1)
