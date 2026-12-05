"""Check cross-split overlap by group id and normalized plate text."""
from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path


def normalize(value: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", (value or "").upper())


def keys_for(row: dict[str, str]) -> set[tuple[str, str]]:
    keys: set[tuple[str, str]] = set()
    group = (row.get("group_id") or "").strip()
    plate = normalize(row.get("plate_text") or row.get("ground_truth") or "")
    if group:
        keys.add(("group", group))
    if plate:
        keys.add(("plate", plate))
    return keys


def load(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", required=True, type=Path)
    parser.add_argument("--val", required=True, type=Path)
    parser.add_argument("--test", required=True, type=Path)
    args = parser.parse_args()

    files = {"train": args.train, "val": args.val, "test": args.test}
    seen: dict[tuple[str, str], str] = {}
    errors: list[str] = []
    for split, path in files.items():
        for line, row in enumerate(load(path), start=2):
            for key in keys_for(row):
                previous = seen.get(key)
                if previous is not None and previous != split:
                    errors.append(
                        f"{key[0]} overlap at {path}:{line}: {previous} and {split}"
                    )
                else:
                    seen[key] = split
    if errors:
        raise SystemExit("\n".join(errors))
    print("No group_id or normalized plate_text overlap detected.")
    print("Note: this does not detect visual near-duplicates without image hashing.")


if __name__ == "__main__":
    main()
