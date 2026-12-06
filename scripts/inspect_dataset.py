"""Inventory a local dataset archive without exposing plate text or image contents."""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}
ANNOTATION_EXTENSIONS = {".txt", ".xml", ".json", ".csv", ".yaml", ".yml", ".mat"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("results/data_audit/inventory.json"))
    args = parser.parse_args()

    root = args.root.expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"Dataset root is not a directory: {root}")

    extensions: Counter[str] = Counter()
    per_directory: dict[str, dict[str, int]] = defaultdict(
        lambda: {"images": 0, "annotations": 0, "other": 0}
    )
    image_bytes = 0
    image_count = 0
    annotation_count = 0
    total_files = 0

    for path in root.rglob("*"):
        if not path.is_file():
            continue
        total_files += 1
        extension = path.suffix.lower() or "[no extension]"
        extensions[extension] += 1
        relative_parent = path.parent.relative_to(root).as_posix() or "."
        if extension in IMAGE_EXTENSIONS:
            image_count += 1
            image_bytes += path.stat().st_size
            per_directory[relative_parent]["images"] += 1
        elif extension in ANNOTATION_EXTENSIONS:
            annotation_count += 1
            per_directory[relative_parent]["annotations"] += 1
        else:
            per_directory[relative_parent]["other"] += 1

    result = {
        "dataset_root_name": root.name,
        "total_files": total_files,
        "image_count": image_count,
        "annotation_file_count": annotation_count,
        "image_bytes_total": image_bytes,
        "extensions": dict(sorted(extensions.items())),
        "directories": dict(sorted(per_directory.items())),
        "note": "Inventory only: annotation semantics, image integrity, labels and data rights require separate validation.",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(f"Saved inventory to: {args.output}")


if __name__ == "__main__":
    main()
