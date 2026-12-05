"""Deterministic group-aware train/validation/test split for CSV manifests."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

from alpr.data import split_rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--train", type=float, default=0.8)
    parser.add_argument("--val", type=float, default=0.1)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    with args.input.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError("CSV must contain a header")
        rows = list(reader)
        fieldnames = reader.fieldnames
    result = split_rows(rows, args.train, args.val, args.seed)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, split in result.items():
        path = args.output_dir / f"{name}.csv"
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(split)
        print(f"{name}: {len(split)} rows -> {path}")


if __name__ == "__main__":
    main()
