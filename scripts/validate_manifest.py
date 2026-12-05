"""Validate a plate-crop CSV manifest and referenced image files."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

import cv2

from alpr.data import find_split_overlaps, normalize_plate


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_rows(rows: list[dict[str, str]], image_root: Path) -> dict:
    issues: list[dict[str, str | int]] = []
    seen_paths: dict[str, int] = {}
    seen_hashes: dict[str, tuple[str, int]] = {}
    condition_counts: Counter[str] = Counter()
    split_counts: Counter[str] = Counter()
    group_sizes: Counter[str] = Counter()
    plate_group_ids: dict[str, set[str]] = defaultdict(set)
    image_count = 0
    readable_count = 0

    def issue(row_number: int, code: str, severity: str = "error") -> None:
        issues.append({"row": row_number, "code": code, "severity": severity})

    for row_number, row in enumerate(rows, start=2):
        image_value = (row.get("image_path") or "").strip()
        ground_truth = normalize_plate(row.get("ground_truth") or row.get("plate_text") or "")
        group_id = (row.get("group_id") or "").strip()
        condition = (row.get("condition") or "unspecified").strip() or "unspecified"
        split = (row.get("split") or "unspecified").strip() or "unspecified"
        condition_counts[condition] += 1
        split_counts[split] += 1

        if not image_value:
            issue(row_number, "missing_image_path")
            continue
        path = Path(image_value)
        if not path.is_absolute():
            path = image_root / path
        path = path.resolve()
        if not path.is_file():
            issue(row_number, "image_not_found")
            continue
        image_count += 1

        path_key = str(path).casefold()
        if path_key in seen_paths:
            issue(row_number, "duplicate_image_path")
        else:
            seen_paths[path_key] = row_number

        image = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
        if image is None or image.size == 0:
            issue(row_number, "unreadable_image")
            continue
        readable_count += 1

        try:
            file_hash = sha256_file(path)
        except OSError:
            issue(row_number, "image_hash_failed", "warning")
            file_hash = ""
        if file_hash:
            previous = seen_hashes.get(file_hash)
            if previous is not None:
                previous_split, _ = previous
                code = (
                    "exact_duplicate_cross_split"
                    if previous_split != split
                    else "exact_duplicate_image"
                )
                issue(
                    row_number,
                    code,
                    "error" if previous_split != split else "warning",
                )
            else:
                seen_hashes[file_hash] = (split, row_number)

        if not ground_truth:
            issue(row_number, "missing_ground_truth")
        if not group_id and not ground_truth:
            issue(row_number, "missing_grouping_key")

        if group_id:
            group_sizes[group_id] += 1
        if ground_truth and group_id:
            plate_group_ids[ground_truth].add(group_id)

        bbox_columns = ("x1", "y1", "x2", "y2")
        present_bbox_columns = [
            column for column in bbox_columns if (row.get(column) or "").strip()
        ]
        if present_bbox_columns and len(present_bbox_columns) != 4:
            issue(row_number, "incomplete_bbox")
        elif len(present_bbox_columns) == 4:
            try:
                x1, y1, x2, y2 = (float(row[column]) for column in bbox_columns)
                if not (x2 > x1 and y2 > y1):
                    issue(row_number, "invalid_bbox_geometry")
                elif x1 < 0 or y1 < 0 or x2 > image.shape[1] or y2 > image.shape[0]:
                    issue(row_number, "bbox_out_of_image_bounds", "warning")
            except (TypeError, ValueError):
                issue(row_number, "non_numeric_bbox")

    duplicate_plate_group_count = sum(
        len(groups) > 1 for groups in plate_group_ids.values()
    )
    split_names = {
        row.get("split", "").strip()
        for row in rows
        if row.get("split", "").strip()
    }
    leakage_overlap_count = 0
    if len(split_names) > 1:
        splits: dict[str, list[dict[str, str]]] = defaultdict(list)
        for row in rows:
            split_name = (row.get("split") or "").strip()
            if split_name:
                splits[split_name].append(row)
        leakage_overlap_count = len(find_split_overlaps(dict(splits)))
        if leakage_overlap_count:
            issue(0, "cross_split_group_or_plate_overlap")

    error_count = sum(item["severity"] == "error" for item in issues)
    warning_count = sum(item["severity"] == "warning" for item in issues)
    return {
        "rows": len(rows),
        "existing_image_files": image_count,
        "readable_images": readable_count,
        "unique_image_paths": len(seen_paths),
        "unique_exact_image_hashes": len(seen_hashes),
        "unique_group_ids": len(group_sizes),
        "duplicate_plate_with_multiple_group_ids": duplicate_plate_group_count,
        "cross_split_overlap_count": leakage_overlap_count,
        "conditions": dict(sorted(condition_counts.items())),
        "splits": dict(sorted(split_counts.items())),
        "errors": error_count,
        "warnings": warning_count,
        "issues": issues,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--image-root", type=Path, default=Path("."))
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("results/data_audit/manifest_validation.json"),
    )
    args = parser.parse_args()

    with args.manifest.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or "image_path" not in reader.fieldnames:
            raise ValueError("Manifest must include an image_path column")
        rows = list(reader)

    report = validate_rows(rows, args.image_root.resolve())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(
        {key: value for key, value in report.items() if key != "issues"},
        indent=2,
    ))
    print(f"Detailed report saved to: {args.output}")
    if report["errors"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
