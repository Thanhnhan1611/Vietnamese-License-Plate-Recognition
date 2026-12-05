"""CLI for validating a local plate-crop CSV manifest."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from alpr.manifest import validate_manifest_rows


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

    report = validate_manifest_rows(rows, args.image_root.resolve())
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
