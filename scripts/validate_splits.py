"""Check cross-split overlap by group id and normalized plate text."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

from alpr.data import find_split_overlaps


def load(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", required=True, type=Path)
    parser.add_argument("--val", required=True, type=Path)
    parser.add_argument("--test", required=True, type=Path)
    args = parser.parse_args()

    splits = {
        "train": load(args.train),
        "val": load(args.val),
        "test": load(args.test),
    }
    errors = find_split_overlaps(splits)
    if errors:
        raise SystemExit("\\n".join(errors))
    print("No group_id or normalized plate_text overlap detected.")
    print("Note: this does not detect visual near-duplicates without image hashing.")


if __name__ == "__main__":
    main()
